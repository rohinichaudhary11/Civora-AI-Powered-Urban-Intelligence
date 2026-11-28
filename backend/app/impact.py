from sqlalchemy import select
from sqlalchemy.orm import Session
from .models import Incident

def build_impact_network(db: Session, incident_id: str | None = None, city: str = "Meerut") -> dict:
    query = select(Incident).where(Incident.city == city).order_by(Incident.reported_at.desc())
    if incident_id: query = query.where(Incident.incident_id == incident_id)
    incidents = list(db.scalars(query.limit(20)).all())
    nodes: dict[str, dict] = {}
    edges: list[dict] = []
    def add_node(node_id: str, label: str, node_type: str, evidence: str, detail: str) -> None:
        nodes.setdefault(node_id, {"id": node_id, "label": label, "type": node_type, "evidence": evidence, "detail": detail})
    for incident in incidents:
        incident_node = f"incident:{incident.incident_id}"
        locality_node = f"locality:{incident.locality}"
        department_node = f"department:{incident.department}"
        add_node(incident_node, incident.title, "Incident", "verified_observation", f"Persisted incident {incident.incident_id}; synthetic={incident.is_synthetic}.")
        add_node(locality_node, incident.locality, "Locality", "geographic_relationship", "Locality is taken from the incident record.")
        add_node(department_node, incident.department, "Department", "verified_observation", "Department is the persisted routing field.")
        edges.extend([{ "source": incident_node, "target": locality_node, "relationship": "NEAR", "evidence": "geographic_relationship", "confidence": 1.0 }, { "source": incident_node, "target": department_node, "relationship": "ASSIGNED_TO", "evidence": "verified_observation", "confidence": 1.0 }])
        if incident.rainfall_mm > 0:
            rainfall_node = f"rainfall:{incident.incident_id}"
            add_node(rainfall_node, f"{incident.rainfall_mm} mm rainfall", "Weather observation", "verified_observation", "Rainfall value persisted on the incident record; it is not a live weather feed.")
            edges.append({"source": rainfall_node, "target": incident_node, "relationship": "POTENTIALLY_CONTRIBUTES_TO", "evidence": "potential_impact", "confidence": 0.5})
    return {"city": city, "nodes": list(nodes.values()), "edges": edges, "evidence_legend": {"verified_observation": "Stored incident or routing fact.", "geographic_relationship": "Relationship derived from a shared locality field.", "potential_impact": "A hypothesis requiring investigation; not a confirmed impact."}, "synthetic_data": all(incident.is_synthetic for incident in incidents) if incidents else True}
