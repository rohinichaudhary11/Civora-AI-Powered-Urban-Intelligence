from django.urls import path

from .views import AnomalyView, ClassifyIncidentView, DuplicateDetectionView, EvaluationView, RiskView

urlpatterns = [
    path("incidents/<str:incident_id>/classify", ClassifyIncidentView.as_view(), name="classify-incident"),
    path("incidents/<str:incident_id>/detect-duplicates", DuplicateDetectionView.as_view(), name="detect-duplicates"),
    path("incidents/<str:incident_id>/risk", RiskView.as_view(), name="incident-risk"),
    path("analytics/anomalies", AnomalyView.as_view(), name="anomalies"),
    path("ml/evaluation", EvaluationView.as_view(), name="ml-evaluation"),
]
