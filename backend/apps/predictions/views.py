from rest_framework.response import Response
from rest_framework.views import APIView

from apps.incidents.models import Incident
from services.ml.anomaly import anomaly_summary
from services.ml.classification import classify_incident
from services.ml.duplicate_detection import duplicate_candidates
from services.ml.evaluation import evaluate_incidents
from services.ml.risk import risk_assessment

from .serializers import MLPredictionSerializer


def find_incident(incident_id):
    try:
        return Incident.objects.get(incident_id=incident_id)
    except Incident.DoesNotExist:
        return None


class ClassifyIncidentView(APIView):
    def post(self, request, incident_id):
        incident = find_incident(incident_id)
        if incident is None:
            return Response({"detail": "Incident not found"}, status=404)
        try:
            return Response(MLPredictionSerializer(classify_incident(incident)).data)
        except Exception:
            return Response({"detail": "Incident classification is temporarily unavailable"}, status=503)


class DuplicateDetectionView(APIView):
    def post(self, request, incident_id):
        incident = find_incident(incident_id)
        if incident is None:
            return Response({"detail": "Incident not found"}, status=404)
        try:
            return Response(duplicate_candidates(incident))
        except Exception:
            return Response({"detail": "Duplicate detection is temporarily unavailable"}, status=503)


class RiskView(APIView):
    def get(self, request, incident_id):
        incident = find_incident(incident_id)
        if incident is None:
            return Response({"detail": "Incident not found"}, status=404)
        locality_count = Incident.objects.filter(city=incident.city, locality=incident.locality).count()
        return Response(risk_assessment(incident, locality_count))


class AnomalyView(APIView):
    def get(self, request):
        try:
            return Response(anomaly_summary(request.query_params.get("city", "Meerut")))
        except Exception:
            return Response({"detail": "Incident anomaly analysis is temporarily unavailable"}, status=503)


class EvaluationView(APIView):
    def get(self, request):
        try:
            return Response(evaluate_incidents())
        except Exception:
            return Response({"detail": "Model evaluation is temporarily unavailable"}, status=503)
