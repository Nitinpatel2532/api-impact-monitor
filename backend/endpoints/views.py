from rest_framework import parsers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from monitoring.serializers import CheckResultSerializer
from monitoring.services import check_endpoint

from .models import Endpoint
from .serializers import EndpointSerializer


class EndpointViewSet(viewsets.ModelViewSet):
    serializer_class = EndpointSerializer
    # Headers are a nested object, so only JSON bodies are accepted.
    parser_classes = [parsers.JSONParser]
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_queryset(self):
        # Another user's endpoint is not in this list, so it returns 404.
        return Endpoint.objects.filter(user=self.request.user).order_by("-id")

    def perform_create(self, serializer):
        # The owner comes from the token, never from the request body.
        serializer.save(user=self.request.user)

    @action(detail=True, methods=["post"], url_path="check-now")
    def check_now(self, request, pk=None):
        # get_object uses get_queryset, so only the owner can start a check.
        result = check_endpoint(self.get_object())
        return Response(CheckResultSerializer(result).data)
