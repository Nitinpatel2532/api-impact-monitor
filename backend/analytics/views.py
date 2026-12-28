from datetime import timedelta

from django.db.models import Avg, Count, Q
from django.db.models.functions import TruncHour
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import NotFound
from rest_framework.response import Response
from rest_framework.views import APIView

from endpoints.models import Endpoint
from monitoring.models import CheckResult, Incident
from schemas.impact import find_affected_modules
from schemas.models import SchemaChange

HOURS = 24
RECENT_CHANGES = 5


class SummaryView(APIView):
    """Numbers and charts of the last 24 hours.

    For all endpoints of the user, or for one with ?endpoint=<id>.
    """

    def get(self, request):
        endpoints = Endpoint.objects.filter(user=request.user)
        endpoint_id = request.query_params.get("endpoint")
        if endpoint_id is not None:
            if not endpoint_id.isdecimal():
                raise NotFound()
            endpoint = get_object_or_404(endpoints, id=endpoint_id)
            endpoints = endpoints.filter(id=endpoint.id)

        this_hour = timezone.localtime().replace(minute=0, second=0, microsecond=0)
        first_hour = this_hour - timedelta(hours=HOURS - 1)
        results = CheckResult.objects.filter(
            endpoint__in=endpoints, checked_at__gte=first_hour
        )
        totals = results.aggregate(
            checks=Count("id"),
            failed=Count("id", filter=Q(is_success=False)),
            average=Avg("response_time_ms"),
        )
        down = Incident.objects.filter(
            endpoint__in=endpoints, endpoint__is_active=True, resolved_at=None
        )

        return Response(
            {
                "total_endpoints": endpoints.count(),
                "down_endpoints": down.values("endpoint").distinct().count(),
                "uptime_percent": get_uptime(totals["checks"], totals["failed"]),
                "average_response_time_ms": round_or_none(totals["average"]),
                "hourly": get_hourly(results, first_hour),
                "recent_breaking_changes": get_recent_breaking_changes(endpoints),
            }
        )


def get_uptime(checks, failed):
    return round((checks - failed) * 100 / checks, 2) if checks else None


def round_or_none(value):
    return None if value is None else round(value)


def get_hourly(results, first_hour):
    """Return one item per hour, also for the hours without any check."""
    rows = (
        results.annotate(hour=TruncHour("checked_at"))
        .values("hour")
        .annotate(
            passed=Count("id", filter=Q(is_success=True)),
            failed=Count("id", filter=Q(is_success=False)),
            average=Avg("response_time_ms"),
        )
    )
    rows_by_hour = {row["hour"]: row for row in rows}

    hourly = []
    for number in range(HOURS):
        hour = first_hour + timedelta(hours=number)
        row = rows_by_hour.get(hour, {"passed": 0, "failed": 0, "average": None})
        hourly.append(
            {
                "hour": hour,
                "passed": row["passed"],
                "failed": row["failed"],
                "average_response_time_ms": round_or_none(row["average"]),
            }
        )
    return hourly


def get_recent_breaking_changes(endpoints):
    changes = (
        SchemaChange.objects.filter(endpoint__in=endpoints, severity="breaking")
        .select_related("endpoint", "new_version")
        .prefetch_related("endpoint__impact_mappings")
        .order_by("-id")[:RECENT_CHANGES]
    )
    return [
        {
            "id": change.id,
            "endpoint": change.endpoint_id,
            "endpoint_name": change.endpoint.name,
            "field_path": change.field_path,
            "change_type": change.change_type,
            "affected_modules": find_affected_modules(
                change.field_path, change.severity, change.endpoint.impact_mappings.all()
            ),
            "detected_at": change.new_version.created_at,
        }
        for change in changes
    ]
