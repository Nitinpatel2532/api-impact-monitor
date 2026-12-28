import redis
from django.conf import settings
from django.contrib import admin
from django.db import connection
from django.http import JsonResponse
from django.urls import include, path


def health(request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    redis.from_url(settings.REDIS_URL).ping()
    return JsonResponse({"status": "ok", "database": "ok", "redis": "ok"})


urlpatterns = [
    path("api/health/", health),
    path("api/auth/", include("accounts.urls")),
    path("api/endpoints/", include("endpoints.urls")),
    path("api/analytics/", include("analytics.urls")),
    path("api/", include("monitoring.urls")),
    path("api/", include("schemas.urls")),
]

if settings.DEBUG:
    # Not on the live site: nobody uses it there, so it would only be a risk.
    urlpatterns.append(path("admin/", admin.site.urls))
