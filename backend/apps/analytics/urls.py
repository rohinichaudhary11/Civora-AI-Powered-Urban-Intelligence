from django.urls import path

from .views import CSVView, DataSourceListView, DataSourceLogsView, DataSourceTestView, HeatmapView, ImpactNetworkView, PDFView, SummaryView, TrendsView

urlpatterns = [
    path("analytics/summary", SummaryView.as_view(), name="analytics-summary"),
    path("analytics/heatmap", HeatmapView.as_view(), name="analytics-heatmap"),
    path("analytics/incidents.csv", CSVView.as_view(), name="analytics-csv"),
    path("analytics/report.pdf", PDFView.as_view(), name="analytics-pdf"),
    path("dashboard/trends", TrendsView.as_view(), name="dashboard-trends"),
    path("impact-network", ImpactNetworkView.as_view(), name="impact-network"),
    path("impact-network/<str:incident_id>", ImpactNetworkView.as_view(), name="incident-impact-network"),
    path("data-sources", DataSourceListView.as_view(), name="data-sources"),
    path("data-sources/<str:source_key>/logs", DataSourceLogsView.as_view(), name="data-source-logs"),
    path("data-sources/<str:source_key>/test", DataSourceTestView.as_view(), name="data-source-test"),
]
