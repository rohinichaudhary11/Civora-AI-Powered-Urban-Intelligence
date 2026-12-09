from datetime import datetime, timezone
from uuid import uuid4

from django.http import HttpResponse
from rest_framework.response import Response
from rest_framework.views import APIView

from .services import csv_export, data_sources, heatmap, impact_network, pdf_report, source_logs, summary, trends
from .serializers import DataSourceSerializer, DataSyncLogSerializer


class SummaryView(APIView):
    def get(self, request):
        return Response(summary(request.query_params.get("city", "Meerut")))


class HeatmapView(APIView):
    def get(self, request):
        return Response(heatmap(request.query_params.get("city", "Meerut")))


class TrendsView(APIView):
    def get(self, request):
        try:
            days = int(request.query_params.get("days", "7"))
        except ValueError:
            return Response({"detail": "days must be an integer"}, status=422)
        if not 1 <= days <= 31:
            return Response({"detail": "days must be between 1 and 31"}, status=422)
        return Response(trends(request.query_params.get("city", "Meerut"), days))


class CSVView(APIView):
    def get(self, request):
        city = request.query_params.get("city", "Meerut")
        return HttpResponse(csv_export(city), content_type="text/csv", headers={"Content-Disposition": f"attachment; filename=civora-{city.lower()}-incidents.csv"})


class PDFView(APIView):
    def get(self, request):
        city = request.query_params.get("city", "Meerut")
        return HttpResponse(pdf_report(city), content_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=civora-{city.lower()}-report.pdf"})


class ImpactNetworkView(APIView):
    def get(self, request, incident_id=None):
        if incident_id and not impact_network(request.query_params.get("city", "Meerut"), incident_id)["nodes"]:
            return Response({"detail": "Incident not found"}, status=404)
        return Response(impact_network(request.query_params.get("city", "Meerut"), incident_id))


class DataSourceListView(APIView):
    def get(self, request):
        return Response(DataSourceSerializer(data_sources(), many=True).data)


class DataSourceLogsView(APIView):
    def get(self, request, source_key):
        source, logs = source_logs(source_key)
        if source is None:
            return Response({"detail": "Data source not found"}, status=404)
        return Response(DataSyncLogSerializer(logs, many=True).data)


class DataSourceTestView(APIView):
    def post(self, request, source_key):
        source, _ = source_logs(source_key)
        if source is None:
            return Response({"detail": "Data source not found"}, status=404)
        if source.is_synthetic:
            result = ("ok", "Local synthetic dataset is available.", source.record_count)
        else:
            result = ("unavailable", "Connector is not configured; no live availability is being claimed.", 0)
        now = datetime.now(timezone.utc)
        log = DataSyncLog.objects.create(id=str(uuid4()), data_source=source, started_at=now, completed_at=now, status=result[0], records_seen=result[2], message=result[1])
        return Response(DataSyncLogSerializer(log).data, status=201)
