import csv
import io
from datetime import datetime, timezone
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from .models import Incident

def summary(db: Session, city: str = "Meerut") -> dict:
    rows = db.scalars(select(Incident).where(Incident.city == city)).all()
    by_severity: dict[str, int] = {}
    by_type: dict[str, int] = {}
    for row in rows:
        by_severity[row.severity] = by_severity.get(row.severity, 0) + 1
        by_type[row.incident_type] = by_type.get(row.incident_type, 0) + 1
    return {"city": city, "total": len(rows), "by_severity": by_severity, "by_type": by_type, "generated_at": datetime.now(timezone.utc).isoformat(), "synthetic_data": all(row.is_synthetic for row in rows) if rows else True}

def csv_export(db: Session, city: str) -> str:
    rows = db.scalars(select(Incident).where(Incident.city == city).order_by(Incident.reported_at.desc())).all()
    out = io.StringIO(); writer = csv.writer(out); writer.writerow(["incident_id", "title", "type", "locality", "severity", "status", "department", "reported_at"])
    for row in rows: writer.writerow([row.incident_id, row.title, row.incident_type, row.locality, row.severity, row.status, row.department, row.reported_at.isoformat()])
    return out.getvalue()

def heatmap(db: Session, city: str) -> list[dict]:
    rows = db.scalars(select(Incident).where(Incident.city == city)).all()
    grouped: dict[str, dict] = {}
    for row in rows:
        item = grouped.setdefault(row.locality, {"locality": row.locality, "latitude": row.latitude, "longitude": row.longitude, "incident_count": 0, "critical_count": 0})
        item["incident_count"] += 1
        item["critical_count"] += int(row.severity == "Critical")
    return sorted(grouped.values(), key=lambda item: (-item["incident_count"], item["locality"]))

def pdf_report(db: Session, city: str) -> bytes:
    stream = io.BytesIO(); pdf = canvas.Canvas(stream, pagesize=A4); data = summary(db, city)
    pdf.setTitle(f"NagarPravah {city} incident report"); pdf.drawString(50, 800, f"NagarPravah Incident Report — {city}"); pdf.drawString(50, 780, f"Generated: {data['generated_at']}"); pdf.drawString(50, 750, f"Total incidents: {data['total']}")
    y = 720; pdf.drawString(50, y, "Severity distribution:"); y -= 20
    for key, value in data["by_severity"].items(): pdf.drawString(70, y, f"{key}: {value}"); y -= 18
    pdf.showPage(); pdf.save(); return stream.getvalue()
