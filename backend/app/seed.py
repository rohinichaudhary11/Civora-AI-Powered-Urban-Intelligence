import random
from datetime import datetime, timedelta, timezone
from sqlalchemy import delete
from .db import Base, SessionLocal, engine
from .models import DataSource, Incident

random.seed(20261128)
LOCALITIES = [("Shastri Nagar", "250004"), ("Sadar Bazaar", "250001"), ("Kanker Khera", "250001"), ("Lohia Nagar", "250002"), ("Mawana Road", "250001"), ("Ganga Nagar", "250001"), ("Partapur", "250103"), ("Begum Bagh", "250002")]
TYPES = ["Waterlogging", "Road Damage", "Garbage Accumulation", "Drainage Blockage", "Tree Fall", "Public Transport Disruption", "Other"]
DEPARTMENTS = {"Waterlogging": "Water Supply and Drainage", "Road Damage": "Public Works Department", "Garbage Accumulation": "Solid Waste Management", "Drainage Blockage": "Water Supply and Drainage", "Tree Fall": "Municipal Corporation", "Public Transport Disruption": "Public Transport", "Other": "Municipal Corporation"}
SEVERITIES = ["Low", "Medium", "High", "Critical"]
STATUSES = ["New", "AI Analysed", "Under Investigation", "Assigned", "In Progress", "Resolved"]
SOURCE_CATALOG = [
    dict(key="synthetic-demo", name="Synthetic Demo Dataset", category="Incident records", status="Synthetic Demo", integration_method="Local seed", source_url=None, attribution="Project-generated synthetic records", record_count=500, freshness="Local", is_synthetic=True),
    dict(key="openstreetmap", name="OpenStreetMap", category="Map tiles", status="Unavailable", integration_method="Tile layer", source_url="https://www.openstreetmap.org/", attribution="© OpenStreetMap contributors", record_count=0, freshness="On demand"),
    dict(key="imd", name="India Meteorological Department", category="Weather", status="Unavailable", integration_method="REST API", source_url="https://mausam.imd.gov.in/", attribution="India Meteorological Department", record_count=0, freshness="Not configured"),
    dict(key="data-gov-in", name="data.gov.in", category="Open data", status="Unavailable", integration_method="REST API", source_url="https://www.data.gov.in/", attribution="Government Open Data License - India", record_count=0, freshness="Not configured"),
    dict(key="bhuvan", name="Bhuvan / NRSC", category="Geospatial", status="Unavailable", integration_method="GIS service", source_url="https://bhuvan-app1.nrsc.gov.in/", attribution="ISRO / NRSC", record_count=0, freshness="Not configured"),
]

def ensure_data_sources(db) -> None:
    for values in SOURCE_CATALOG:
        source = db.query(DataSource).filter(DataSource.key == values["key"]).one_or_none()
        if source is None: db.add(DataSource(**values))
        else:
            for key, value in values.items(): setattr(source, key, value)

def build_incidents() -> list[Incident]:
    now = datetime.now(timezone.utc)
    records = []
    for index in range(500):
        incident_type = random.choice(TYPES); locality, pincode = random.choice(LOCALITIES)
        severity = random.choices(SEVERITIES, weights=[35, 38, 20, 7])[0]
        rainfall = round(random.uniform(0, 110), 1) if incident_type in {"Waterlogging", "Drainage Blockage"} else round(random.uniform(0, 45), 1)
        records.append(Incident(incident_id=f"NP-MRT-{index + 1:04d}", title=f"{incident_type} reported near {locality}", description=f"Synthetic demo report describing {incident_type.lower()} observed near {locality}. This record is generated for product testing and does not represent a real civic event.", incident_type=incident_type, locality=locality, pincode=pincode, latitude=round(28.944 + random.random() * 0.085, 6), longitude=round(77.665 + random.random() * 0.095, 6), reported_at=now - timedelta(days=random.randrange(30), hours=random.randrange(24), minutes=random.randrange(60)), severity=severity, status=random.choice(STATUSES), confidence=round(random.uniform(0.72, 0.99), 2), department=DEPARTMENTS[incident_type], rainfall_mm=rainfall, is_synthetic=True))
    return records

def main() -> None:
    Base.metadata.create_all(engine)
    with SessionLocal.begin() as db:
        db.execute(delete(Incident)); db.add_all(build_incidents()); ensure_data_sources(db)
    print("Seeded 500 deterministic synthetic Meerut incidents.")

if __name__ == "__main__": main()
