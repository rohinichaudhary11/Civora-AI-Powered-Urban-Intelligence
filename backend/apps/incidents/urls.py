from django.urls import path

from .views import DashboardSummaryView, IncidentDetailView, IncidentListView, IncidentLocationsView, MapIncidentsView

urlpatterns = [
    path("incidents", IncidentListView.as_view(), name="incident-list"),
    path("incidents/locations", IncidentLocationsView.as_view(), name="incident-locations"),
    path("incidents/<str:incident_id>", IncidentDetailView.as_view(), name="incident-detail"),
    path("maps/incidents", MapIncidentsView.as_view(), name="map-incidents"),
    path("dashboard/summary", DashboardSummaryView.as_view(), name="dashboard-summary"),
]
