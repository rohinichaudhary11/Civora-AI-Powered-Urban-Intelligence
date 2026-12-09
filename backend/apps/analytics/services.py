import csv
import io
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from apps.core.models import DataSource, DataSyncLog
from apps.incidents.models import Incident


def summary(city="Meerut"):
    rows = Incident.objects.filter(city=city)
    by_severity = Counter(rows.values_list("severity", flat=True))
    by_type = Counter(rows.values_list("incident_type", flat=True))
    return {"city": city, "total": rows.count(), "by_severity": dict(by_severity), "by_type": dict(by_type), "generated_at": datetime.now(timezone.utc).isoformat(), "synthetic_data": not rows.filter(is_synthetic=False).exists()}


def heatmap(city="Meerut"):
    grouped = {}
    for row in Incident.objects.filter(city=city):
        item = grouped.setdefault(row.locality, {"locality": row.locality, "latitude": row.latitude, "longitude": row.longitude, "incident_count": 0, "critical_count": 0})
        item["incident_count"] += 1
        item["critical_count"] += int(row.severity == "Critical")
    return sorted(grouped.values(), key=lambda item: (-item["incident_count"], item["locality"]))


def csv_export(city="Meerut"):
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(["incident_id", "title", "type", "locality", "severity", "status", "department", "reported_at"])
    for row in Incident.objects.filter(city=city).order_by("-reported_at"):
        writer.writerow([row.incident_id, row.title, row.incident_type, row.locality, row.severity, row.status, row.department, row.reported_at.isoformat()])
    return stream.getvalue()


def pdf_report(city="Meerut"):
    stream = io.BytesIO()
    pdf = canvas.Canvas(stream, pagesize=A4)
    data = summary(city)
    pdf.setTitle(f"Civora {city} incident report")
    pdf.drawString(50, 800, f"Civora Incident Report — {city}")
    pdf.drawString(50, 780, f"Generated: {data['generated_at']}")
    pdf.drawString(50, 750, f"Total incidents: {data['total']}")
    y = 720
    pdf.drawString(50, y, "Severity distribution:")
    for key, value in data["by_severity"].items():
        y -= 18
        pdf.drawString(70, y, f"{key}: {value}")
    pdf.showPage()
    pdf.save()
    return stream.getvalue()


def trends(city="Meerut", days=7):
    cutoff = datetime.now(timezone.utc) - timedelta(days=days - 1)
    counts = Counter(row.reported_at.date().isoformat() for row in Incident.objects.filter(city=city, reported_at__gte=cutoff))
    return [{"date": (datetime.now(timezone.utc).date() - timedelta(days=offset)).isoformat(), "count": counts[(datetime.now(timezone.utc).date() - timedelta(days=offset)).isoformat()]} for offset in reversed(range(days))]


def impact_network(city="Meerut", incident_id=None):
    rows = Incident.objects.filter(city=city).order_by("-reported_at")
    if incident_id:
        rows = rows.filter(incident_id=incident_id)
    rows = rows[:20]
    nodes, edges = {}, []

    def add_node(node_id, label, node_type, evidence, detail):
        nodes.setdefault(node_id, {"id": node_id, "label": label, "type": node_type, "evidence": evidence, "detail": detail})

    for row in rows:
        incident_node = f"incident:{row.incident_id}"
        locality_node = f"locality:{row.locality}"
        department_node = f"department:{row.department}"
        add_node(incident_node, row.title, "Incident", "verified_observation", f"Persisted incident {row.incident_id}; synthetic={row.is_synthetic}.")
        add_node(locality_node, row.locality, "Locality", "geographic_relationship", "Locality is taken from the incident record.")
        add_node(department_node, row.department, "Department", "verified_observation", "Department is the persisted routing field.")
        edges.extend([{"source": incident_node, "target": locality_node, "relationship": "NEAR", "evidence": "geographic_relationship", "confidence": 1.0}, {"source": incident_node, "target": department_node, "relationship": "ASSIGNED_TO", "evidence": "verified_observation", "confidence": 1.0}])
        if row.rainfall_mm > 0:
            rainfall_node = f"rainfall:{row.incident_id}"
            add_node(rainfall_node, f"{row.rainfall_mm} mm rainfall", "Weather observation", "verified_observation", "Rainfall value persisted on the incident record; it is not a live weather feed.")
            edges.append({"source": rainfall_node, "target": incident_node, "relationship": "POTENTIALLY_CONTRIBUTES_TO", "evidence": "potential_impact", "confidence": 0.5})
    return {"city": city, "nodes": list(nodes.values()), "edges": edges, "synthetic_data": not any(not row.is_synthetic for row in rows)}


def data_sources():
    return list(DataSource.objects.order_by("name"))


def source_logs(source_key):
    source = DataSource.objects.filter(key=source_key).first()
    if source is None:
        return None, []
    return source, list(DataSyncLog.objects.filter(data_source=source).order_by("-started_at")[:20])
