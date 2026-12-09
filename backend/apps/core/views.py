from django.db import connection
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        from django.conf import settings

        return Response({"status": "ok", "service": "api", "demo_mode": settings.DEMO_MODE})


class DatabaseHealthView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT PostGIS_Full_Version()")
                version = cursor.fetchone()[0]
            return Response({"status": "ok", "service": "postgresql-postgis", "postgis_version": version})
        except Exception:
            return Response({"status": "unavailable", "service": "postgresql-postgis"}, status=503)
