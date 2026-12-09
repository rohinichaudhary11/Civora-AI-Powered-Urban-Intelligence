from math import asin, cos, radians, sin, sqrt

from django.conf import settings
from django.db.models import Count, Q
from django.core.paginator import EmptyPage, Paginator
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Incident
from .serializers import IncidentReadSerializer, IncidentWriteSerializer

if settings.USE_GEODJANGO:
    from django.contrib.gis.db.models.functions import Distance
    from django.contrib.gis.geos import Point


def filtered_incidents(params):
    query = Incident.objects.all()
    for field in ("state", "city", "incident_type", "severity", "status"):
        if params.get(field):
            query = query.filter(**{field: params[field]})
    search = params.get("search", "").strip()
    if search:
        query = query.filter(
            Q(incident_id__icontains=search)
            | Q(title__icontains=search)
            | Q(description__icontains=search)
            | Q(incident_type__icontains=search)
            | Q(locality__icontains=search)
            | Q(city__icontains=search)
            | Q(district__icontains=search)
        )
    return query


def paginated_response(query, request):
    try:
        page_number = int(request.query_params.get("page", "1"))
        page_size = int(request.query_params.get("page_size", "25"))
    except ValueError as error:
        raise ValueError("page and page_size must be integers") from error
    if page_number < 1 or page_size < 1 or page_size > 500:
        raise ValueError("page and page_size are outside the allowed range")
    total = query.count()
    paginator = Paginator(query.order_by("-reported_at", "-id"), page_size)
    try:
        page = paginator.page(page_number)
    except EmptyPage:
        items = []
    else:
        items = page.object_list
    return {"items": IncidentReadSerializer(items, many=True).data, "total": total, "page": page_number, "page_size": page_size, "total_pages": paginator.num_pages if total else 0}


class IncidentListView(APIView):
    def get(self, request):
        try:
            return Response(paginated_response(filtered_incidents(request.query_params), request))
        except ValueError as error:
            return Response({"detail": str(error)}, status=422)

    def post(self, request):
        serializer = IncidentWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        incident = serializer.save()
        if settings.USE_GEODJANGO:
            incident.location = Point(incident.longitude, incident.latitude, srid=4326)
            incident.save(update_fields=["location"])
        return Response(IncidentReadSerializer(incident).data, status=status.HTTP_201_CREATED)


class IncidentDetailView(APIView):
    def get(self, request, incident_id):
        try:
            incident = Incident.objects.get(incident_id=incident_id)
        except Incident.DoesNotExist:
            return Response({"detail": "Incident not found"}, status=404)
        return Response(IncidentReadSerializer(incident).data)


class IncidentLocationsView(APIView):
    def get(self, request):
        rows = Incident.objects.values("state", "city").distinct().order_by("state", "city")
        rows = list(rows)
        return Response({"states": sorted({row["state"] for row in rows}), "cities": [{"name": row["city"], "state": row["state"]} for row in rows]})


class MapIncidentsView(IncidentListView):
    def get(self, request):
        latitude = request.query_params.get("latitude")
        longitude = request.query_params.get("longitude")
        if (latitude is None) != (longitude is None):
            return Response({"detail": "latitude and longitude must be provided together"}, status=422)
        query = filtered_incidents(request.query_params)
        if latitude is not None and longitude is not None:
            try:
                latitude = float(latitude)
                longitude = float(longitude)
                radius = float(request.query_params.get("radius_km", "25"))
            except ValueError:
                return Response({"detail": "coordinates and radius_km must be numeric"}, status=422)
            if not -90 <= latitude <= 90 or not -180 <= longitude <= 180 or not 0 < radius <= 100:
                return Response({"detail": "coordinates or radius_km are outside the allowed range"}, status=422)
            if settings.USE_GEODJANGO:
                point = Point(longitude, latitude, srid=4326)
                query = query.filter(location__distance_lte=(point, radius * 1000)).annotate(distance=Distance("location", point)).order_by("distance", "-reported_at", "-id")
            else:
                rows = list(query)
                rows = [row for row in rows if _distance_km(latitude, longitude, row.latitude, row.longitude) <= radius]
                return _paginate_rows(rows, request)
        try:
            return Response(paginated_response(query, request))
        except ValueError as error:
            return Response({"detail": str(error)}, status=422)


class DashboardSummaryView(APIView):
    def get(self, request):
        city = request.query_params.get("city", "Meerut")
        active = ~Q(status__in=("Resolved", "Rejected"))
        stats = Incident.objects.filter(city=city).aggregate(
            total=Count("id"),
            active=Count("id", filter=active),
            critical=Count("id", filter=active & Q(severity="Critical")),
            locations=Count("locality", distinct=True, filter=active),
            risk_zones=Count("locality", distinct=True, filter=active & Q(severity__in=("Critical", "High"))),
            pending=Count("id", filter=active & Q(status__in=("New", "AI Analysed", "Awaiting Approval"))),
        )
        synthetic = not stats["total"] or not Incident.objects.filter(city=city, is_synthetic=False).exists()
        return Response({"city": city, "active_incidents": stats["active"] or 0, "critical_incidents": stats["critical"] or 0, "affected_locations": stats["locations"] or 0, "high_risk_zones": stats["risk_zones"] or 0, "pending_actions": stats["pending"] or 0, "synthetic_data": synthetic})


def _distance_km(lat1, lon1, lat2, lon2):
    lat1, lat2 = radians(lat1), radians(lat2)
    dlat, dlon = lat2 - lat1, radians(lon2 - lon1)
    value = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 6371 * 2 * asin(sqrt(value))


def _paginate_rows(rows, request):
    try:
        page_number = int(request.query_params.get("page", "1"))
        page_size = int(request.query_params.get("page_size", "25"))
    except ValueError as error:
        raise ValueError("page and page_size must be integers") from error
    if page_number < 1 or page_size < 1 or page_size > 500:
        raise ValueError("page and page_size are outside the allowed range")
    start, end = (page_number - 1) * page_size, page_number * page_size
    return Response({"items": IncidentReadSerializer(rows[start:end], many=True).data, "total": len(rows), "page": page_number, "page_size": page_size, "total_pages": (len(rows) + page_size - 1) // page_size if rows else 0})
