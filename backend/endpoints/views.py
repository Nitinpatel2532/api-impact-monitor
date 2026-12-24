from rest_framework import parsers, viewsets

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
