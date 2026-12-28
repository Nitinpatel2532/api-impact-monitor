from datetime import datetime, timedelta

import pytest
from celery.schedules import crontab
from django.conf import settings
from django.utils import timezone

from config.celery import app
from endpoints.models import Endpoint
from monitoring import services, tasks
from monitoring.models import CheckResult


@pytest.fixture
def queue(monkeypatch):
    """Collect tasks in a list instead of sending them to Redis."""
    sent = []
    monkeypatch.setattr(
        tasks.check_endpoint, "apply_async", lambda **options: sent.append(options)
    )
    return sent


def test_beat_schedule_uses_a_registered_task():
    app.loader.import_default_modules()
    schedule = settings.CELERY_BEAT_SCHEDULE["dispatch-due-checks"]

    assert schedule["task"] in app.tasks
    assert schedule["schedule"] == crontab()


@pytest.mark.django_db
def test_dispatch_queues_only_due_endpoints_once(user, endpoint, queue):
    later = timezone.now() + timedelta(minutes=3)
    Endpoint.objects.create(user=user, name="Later", url=endpoint.url, next_check_at=later)
    Endpoint.objects.create(user=user, name="Paused", url=endpoint.url, is_active=False)

    tasks.dispatch_due_checks()
    tasks.dispatch_due_checks()

    assert queue == [{"args": [endpoint.id], "expires": 300}]
    # Dispatch only fills the queue. The worker makes the call.
    assert not CheckResult.objects.exists()


@pytest.mark.django_db
def test_one_minute_interval_runs_every_minute(endpoint, queue, monkeypatch):
    start = datetime(2030, 1, 1, 10, 0, tzinfo=timezone.get_current_timezone())
    Endpoint.objects.update(interval=1, next_check_at=start)

    # The second run comes slightly less than 60 seconds after the first.
    for now in (
        start + timedelta(milliseconds=20),
        start + timedelta(minutes=1, milliseconds=10),
    ):
        monkeypatch.setattr(services.timezone, "now", lambda now=now: now)
        tasks.dispatch_due_checks()

    assert len(queue) == 2


@pytest.mark.django_db
def test_check_task_saves_a_result(endpoint, fake_send):
    fake_send(200)

    tasks.check_endpoint(endpoint.id)

    assert CheckResult.objects.get().is_success


@pytest.mark.django_db
def test_check_task_skips_paused_and_deleted_endpoints(endpoint, fake_send):
    calls = fake_send(200)
    Endpoint.objects.update(is_active=False)
    tasks.check_endpoint(endpoint.id)

    Endpoint.objects.all().delete()
    tasks.check_endpoint(endpoint.id)

    assert calls == []
