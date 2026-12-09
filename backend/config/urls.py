from django.contrib import admin
from django.http import JsonResponse
from django.urls import path


def health(request):
    return JsonResponse({"status": "ok", "service": "django-api"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/health", health, name="health"),
]
