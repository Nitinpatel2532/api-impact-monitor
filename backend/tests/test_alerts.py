from datetime import timedelta
from io import StringIO

import pytest
from django.core import mail
from django.core.management import call_command
from django.utils import timezone

from alerts import services, tasks
from alerts.models import AlertLog
from config.celery import app
from endpoints.models import ImpactMapping
from monitoring.services import check_endpoint

pytestmark = pytest.mark.django_db


@pytest.fixture
def check(endpoint, fake_send):
    """Run one check for each reply: a status code, or JSON for a 200."""

    def run(*replies):
        for reply in replies:
            if isinstance(reply, int):
                fake_send(reply)
            else:
                fake_send(200, data=reply)
            check_endpoint(endpoint)

    return run


def send_all():
    for alert_id in services.get_pending_alert_ids():
        services.send_alert(alert_id)


def test_one_email_when_the_api_goes_down(check, endpoint):
    check(500)
    assert not AlertLog.objects.exists()

    check(500, 500, 500)
    send_all()
    send_all()

    email = mail.outbox[0]
    assert len(mail.outbox) == 1
    assert email.to == [endpoint.user.email]
    assert email.subject == "[API Monitor] API is down: Products API"
    assert "got 500" in email.body

    alert = AlertLog.objects.get()
    assert alert.status == "sent"
    assert alert.sent_at is not None


def test_one_email_when_the_api_is_up_again(check):
    check(500, 500, 200, 200)
    send_all()

    assert [email.subject.split(":")[0] for email in mail.outbox] == [
        "[API Monitor] API is down",
        "[API Monitor] API is up again",
    ]


def test_next_outage_sends_a_new_email(check):
    check(500, 500, 200, 500, 500)

    types = AlertLog.objects.order_by("id").values_list("alert_type", flat=True)
    assert list(types) == ["down", "recovered", "down"]


def test_breaking_changes_of_one_check_are_one_email(check, endpoint):
    ImpactMapping.objects.create(
        endpoint=endpoint, module_name="Checkout page", field_path="data.price"
    )
    new = {"data": {"price": "1", "discount": 5}}
    check({"data": {"price": 1, "email": "a"}}, new, new)
    send_all()

    assert len(mail.outbox) == 1
    body = mail.outbox[0].body
    assert (
        "- data.price: type changed from integer to string\n  Affected modules: Checkout page"
        in body
    )
    assert "- data.email: removed\n  Affected modules: none mapped" in body
    assert "discount" not in body  # Safe changes are not in the email.


def test_warning_and_safe_changes_send_no_email(check):
    check({"email": "a"}, {"email": None, "discount": 5})

    assert not AlertLog.objects.exists()


def test_failed_email_is_tried_again_and_then_given_up(check, monkeypatch):
    def broken_send_mail(*args, **kwargs):
        raise OSError("Mail server is down")

    check(500, 500)
    alert = AlertLog.objects.get()
    with monkeypatch.context() as patch:
        patch.setattr(services, "send_mail", broken_send_mail)
        send_all()
        alert.refresh_from_db()
        assert (alert.status, alert.attempts) == ("pending", 1)

    send_all()
    alert.refresh_from_db()
    assert (alert.status, alert.attempts) == ("sent", 2)

    AlertLog.objects.update(status="pending", attempts=0)
    monkeypatch.setattr(services, "send_mail", broken_send_mail)
    for _ in range(services.MAX_ATTEMPTS + 2):
        send_all()
    alert.refresh_from_db()
    assert (alert.status, alert.attempts) == ("failed", services.MAX_ATTEMPTS)


def test_alert_already_being_sent_is_skipped(check):
    check(500, 500)
    AlertLog.objects.update(status="sending")

    assert not services.send_alert(AlertLog.objects.get().id)
    assert not services.send_alert(999999)
    assert mail.outbox == []


def test_line_break_in_the_name_does_not_break_the_email(check, endpoint):
    endpoint.name = "Products\nBcc: other@example.com"
    check(500, 500)
    send_all()

    assert mail.outbox[0].subject.endswith("Products Bcc: other@example.com")
    assert mail.outbox[0].recipients() == [endpoint.user.email]


def test_email_has_a_safe_html_version(check, endpoint):
    endpoint.name = "<b>Products</b>"
    check(500, 500)
    send_all()

    html, mime_type = mail.outbox[0].alternatives[0]
    assert mime_type == "text/html"
    assert "API is down: &lt;b&gt;Products&lt;/b&gt;<br>" in html
    assert "<b>" not in html


def test_command_sends_alerts_without_celery(check, endpoint, fake_send):
    check(500)
    fake_send(500)
    output = StringIO()

    call_command("run_due_checks", stdout=output)

    assert "Sent 1 alert(s)." in output.getvalue()
    assert len(mail.outbox) == 1


def test_beat_sends_pending_alerts_to_the_queue(check, settings, monkeypatch):
    app.loader.import_default_modules()
    assert settings.CELERY_BEAT_SCHEDULE["dispatch-alerts"]["task"] in app.tasks

    check(500, 500)
    queue = []
    monkeypatch.setattr(tasks.send_alert, "apply_async", lambda **options: queue.append(options))
    tasks.dispatch_alerts()

    assert queue == [{"args": [AlertLog.objects.get().id], "expires": 60}]


def test_times_are_readable():
    value = timezone.make_aware(timezone.datetime(2026, 1, 5, 9, 30)) + timedelta(minutes=5)

    assert services.format_time(value) == "05 Jan 2026, 09:35 IST"
