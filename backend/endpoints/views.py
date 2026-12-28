from django.conf import settings
from django.db.models import Exists, OuterRef, Subquery
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import parsers, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.response import Response

from monitoring.models import CheckResult, Incident
from monitoring.pagination import HistoryPagination
from monitoring.serializers import CheckResultSerializer
from monitoring.services import check_endpoint
from schemas.serializers import SchemaChangeSerializer

from .models import Endpoint
from .serializers import EndpointSerializer, ImpactMappingSerializer


class EndpointViewSet(viewsets.ModelViewSet):
    serializer_class = EndpointSerializer
    # Headers are a nested object, so only JSON bodies are accepted.
    parser_classes = [parsers.JSONParser]
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_queryset(self):
        # Another user's endpoint is not in this list, so it returns 404.
        endpoints = Endpoint.objects.filter(user=self.request.user).order_by("-id")

        # Read the data for "status" in the same query, not once per endpoint.
        last_check = CheckResult.objects.filter(endpoint=OuterRef("pk")).order_by(
            "-checked_at", "-id"
        )
        open_incident = Incident.objects.filter(endpoint=OuterRef("pk"), resolved_at=None)
        return endpoints.annotate(
            last_checked_at=Subquery(last_check.values("checked_at")[:1]),
            last_is_success=Subquery(last_check.values("is_success")[:1]),
            is_down=Exists(open_incident),
        )

    def perform_create(self, serializer):
        limit = settings.MAX_ENDPOINTS_PER_USER
        if self.request.user.endpoints.count() >= limit:
            raise ValidationError({"detail": f"You can add up to {limit} endpoints."})
        # The owner comes from the token, never from the request body.
        serializer.save(user=self.request.user)

    def perform_update(self, serializer):
        new_interval = serializer.validated_data.get("interval")
        if new_interval and new_interval != serializer.instance.interval:
            # Without this, the new interval would start only after the old one ends.
            serializer.save(next_check_at=timezone.now())
        else:
            serializer.save()

    @action(detail=True, methods=["post"], url_path="check-now")
    def check_now(self, request, pk=None):
        # get_object uses get_queryset, so only the owner can start a check.
        result = check_endpoint(self.get_object())
        if result is None:
            raise NotFound()
        return Response(CheckResultSerializer(result).data)

    @action(detail=True, pagination_class=HistoryPagination)
    def results(self, request, pk=None):
        results = self.get_object().results.order_by("-checked_at", "-id")
        page = self.paginate_queryset(results)
        return self.get_paginated_response(CheckResultSerializer(page, many=True).data)

    @action(detail=True, pagination_class=HistoryPagination)
    def changes(self, request, pk=None):
        changes = self.get_object().schema_changes.with_details().order_by("-id")
        page = self.paginate_queryset(changes)
        return self.get_paginated_response(SchemaChangeSerializer(page, many=True).data)

    @action(detail=True, methods=["get", "post"])
    def impacts(self, request, pk=None):
        endpoint = self.get_object()
        if request.method == "GET":
            mappings = endpoint.impact_mappings.order_by("module_name", "id")
            return Response(ImpactMappingSerializer(mappings, many=True).data)

        serializer = ImpactMappingSerializer(data=request.data, context={"endpoint": endpoint})
        serializer.is_valid(raise_exception=True)
        serializer.save(endpoint=endpoint)
        return Response(serializer.data, status=201)

    @action(detail=True, methods=["delete"], url_path=r"impacts/(?P<impact_id>[0-9]+)")
    def delete_impact(self, request, pk=None, impact_id=None):
        get_object_or_404(self.get_object().impact_mappings, id=impact_id).delete()
        return Response(status=204)
