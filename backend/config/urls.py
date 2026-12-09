from django.contrib import admin
from django.urls import include, path


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include("apps.core.urls")),
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/", include("apps.predictions.urls")),
    path("api/v1/", include("apps.analytics.urls")),
    path("api/v1/", include("apps.knowledge_base.urls")),
    path("api/v1/", include("apps.ai_assistant.urls")),
    path("api/v1/", include("apps.ai_assistant.rpa_urls")),
    path("api/v1/", include("apps.reports.urls")),
    path("api/v1/", include("apps.incidents.urls")),
]
