from django.urls import path

from .rpa_views import PortalActionCreateView, PortalActionListView, simulated_portal

urlpatterns = [
    path("rpa/portal-actions", PortalActionCreateView.as_view(), name="portal-action-create"),
    path("rpa/portal-actions/list", PortalActionListView.as_view(), name="portal-action-list"),
    path("rpa/portal", simulated_portal, name="simulated-portal"),
]
