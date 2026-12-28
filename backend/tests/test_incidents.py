from datetime import timedelta
from io import StringIO

import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.utils import timezone
from rest_framework.test import APIClient

from endpoints.models import Endpoint
from monitoring import services
from monitoring.models import CheckResult, Incident
from monitoring.services import check_endpoint, claim_due_endpoints

pytestmark = pytest.mark.django_db


@pytest.fixture
def client(user):
    client = APIClient()
    client.force_authenticate(user)
    return client


@pytest.fixture
def other_client():
    client = APIClient()
    client.force_authenticate(
        get_user_model().objects.create_user("b@example.com", "StrongPass123")
    )
    return client


def run_checks(endpoint, fake_send, *status_codes):
    for status_code in status_codes:
        fake_send(status_code)
        check_endpoint(endpoint)


def run_command():
    output = StringIO()
    call_command("run_due_checks", stdout=output)
    return output.getvalue()


@pytest.mark.parametrize("status_codes", [[500], [200, 500], [500, 200, 500]])
def test_no_incident_without_two_failures_in_a_row(endpoint, fake_send, status_codes):
    run_checks(endpoint, fake_send, *status_codes)

    assert not Incident.objects.exists()


def test_two_failures_open_one_incident(endpoint, fake_send):
    run_checks(endpoint, fake_send, 500, 503, 500)

    incident = Incident.objects.get()
    assert incident.started_at == CheckResult.objects.earliest("id").checked_at
    assert incident.resolved_at is None
    assert "503" in incident.reason


def test_success_closes_the_incident(endpoint, fake_send):
    run_checks(endpoint, fake_send, 500, 500, 200, 200)

    # Closed by the first success. The second one must not move the time.
    first_success = CheckResult.objects.filter(is_success=True).earliest("id")
    assert Incident.objects.get().resolved_at == first_success.checked_at


def test_next_outage_opens_a_new_incident(endpoint, fake_send):
    run_checks(endpoint, fake_send, 500, 500, 200, 500, 500)

    assert Incident.objects.count() == 2
    assert Incident.objects.filter(resolved_at=None).count() == 1


def test_failures_of_another_endpoint_are_not_counted(user, endpoint, fake_send):
    other = Endpoint.objects.create(user=user, name="Other", url=endpoint.url)

    run_checks(endpoint, fake_send, 500)
    run_checks(other, fake_send, 500)

    assert not Incident.objects.exists()


def test_endpoint_deleted_during_the_check(endpoint, monkeypatch):
    def delete_then_fail(*args):
        Endpoint.objects.all().delete()
        raise services.UnsafeURLError("Blocked")

    monkeypatch.setattr(services, "call_url", delete_then_fail)

    assert check_endpoint(endpoint) is None
    assert not CheckResult.objects.exists()


def test_command_checks_only_due_and_active_endpoints(user, endpoint, fake_send):
    fake_send(200)
    later = timezone.now() + timedelta(minutes=3)
    Endpoint.objects.create(user=user, name="Later", url=endpoint.url, next_check_at=later)
    Endpoint.objects.create(user=user, name="Paused", url=endpoint.url, is_active=False)

    assert "Checked 1 endpoint(s)." in run_command()
    assert CheckResult.objects.get().endpoint == endpoint

    endpoint.refresh_from_db()
    wait = endpoint.next_check_at - timezone.now()
    assert timedelta(minutes=3) < wait <= timedelta(minutes=5)

    # It is not due any more, so a second run does nothing.
    assert "Checked 0 endpoint(s)." in run_command()


def test_overlapping_runs_do_not_claim_the_same_endpoint(user, endpoint):
    Endpoint.objects.create(user=user, name="Second", url=endpoint.url)
    first_run = claim_due_endpoints()

    claimed = [next(first_run)]
    claimed += claim_due_endpoints()  # A second run starts before the first ends.
    claimed += first_run

    assert len(claimed) == 2
    assert len({item.id for item in claimed}) == 2


def test_new_interval_starts_now(client, endpoint):
    later = timezone.now() + timedelta(days=1)
    Endpoint.objects.update(next_check_at=later)
    url = f"/api/endpoints/{endpoint.id}/"

    client.patch(url, {"name": "New name"}, format="json")
    endpoint.refresh_from_db()
    assert endpoint.next_check_at == later

    client.patch(url, {"interval": 1}, format="json")
    endpoint.refresh_from_db()
    assert endpoint.next_check_at <= timezone.now()


def test_results_api(client, other_client, endpoint, fake_send):
    run_checks(endpoint, fake_send, 200, 500)
    url = f"/api/endpoints/{endpoint.id}/results/"

    data = client.get(url).json()
    assert data["count"] == 2
    assert [item["status_code"] for item in data["results"]] == [500, 200]

    assert other_client.get(url).status_code == 404
    assert APIClient().get(url).status_code == 401


def test_results_api_sends_50_per_page(client, endpoint):
    CheckResult.objects.bulk_create(
        CheckResult(endpoint=endpoint, is_success=True) for _ in range(51)
    )
    url = f"/api/endpoints/{endpoint.id}/results/"

    assert len(client.get(url).json()["results"]) == 50
    assert len(client.get(url, {"page": 2}).json()["results"]) == 1


def test_incidents_api_shows_only_own_incidents(client, other_client, endpoint, fake_send):
    run_checks(endpoint, fake_send, 500, 500)

    incident = client.get("/api/incidents/").json()["results"][0]
    assert incident["endpoint"] == endpoint.id
    assert incident["endpoint_name"] == "Products API"
    assert incident["resolved_at"] is None

    assert other_client.get("/api/incidents/").json()["results"] == []
    assert APIClient().get("/api/incidents/").status_code == 401


def test_status_of_an_endpoint(client, endpoint, fake_send):
    def get_status():
        item = client.get(f"/api/endpoints/{endpoint.id}/").json()
        assert item == client.get("/api/endpoints/").json()[0]
        return item["status"]

    assert get_status() == "pending"
    for status_code, expected in [(200, "up"), (500, "failing"), (500, "down"), (200, "up")]:
        run_checks(endpoint, fake_send, status_code)
        assert get_status() == expected

    client.patch(f"/api/endpoints/{endpoint.id}/", {"is_active": False}, format="json")
    assert get_status() == "paused"


def test_new_endpoint_is_pending(client):
    data = {"name": "New", "url": "https://api.example.com/"}
    created = client.post("/api/endpoints/", data, format="json").json()

    assert (created["status"], created["last_checked_at"]) == ("pending", None)


def test_list_uses_the_same_number_of_queries_for_many_endpoints(
    client, user, endpoint, django_assert_num_queries
):
    for number in range(5):
        Endpoint.objects.create(user=user, name=f"API {number}", url=endpoint.url)

    with django_assert_num_queries(1):
        client.get("/api/endpoints/")
