from django.urls import path

from .views import DatabaseHealthView, HealthView

urlpatterns = [
    path("health", HealthView.as_view(), name="health"),
    path("health/database", DatabaseHealthView.as_view(), name="database-health"),
]
