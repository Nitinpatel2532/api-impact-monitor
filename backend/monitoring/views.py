from rest_framework import generics

from .models import Incident
from .pagination import HistoryPagination
from .serializers import IncidentSerializer


class IncidentListView(generics.ListAPIView):
    serializer_class = IncidentSerializer
    pagination_class = HistoryPagination

    def get_queryset(self):
        return (
            Incident.objects.filter(endpoint__user=self.request.user)
            .select_related("endpoint")
            .order_by("-started_at", "-id")
        )
