from rest_framework import generics
from rest_framework.exceptions import NotFound

from monitoring.pagination import HistoryPagination

from .models import SchemaChange
from .serializers import SchemaChangeSerializer


class SchemaChangeListView(generics.ListAPIView):
    """Changes of all endpoints. Filters: ?endpoint=<id> and ?severity=breaking"""

    serializer_class = SchemaChangeSerializer
    pagination_class = HistoryPagination

    def get_queryset(self):
        changes = SchemaChange.objects.filter(endpoint__user=self.request.user)

        endpoint_id = self.request.query_params.get("endpoint")
        if endpoint_id:
            if not endpoint_id.isdecimal():
                raise NotFound()
            changes = changes.filter(endpoint=endpoint_id)
        severity = self.request.query_params.get("severity")
        if severity:
            changes = changes.filter(severity=severity)
        return changes.with_details().order_by("-id")
