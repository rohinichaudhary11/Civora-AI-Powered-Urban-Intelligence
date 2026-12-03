import random
from datetime import datetime, timedelta, timezone
from sqlalchemy import delete
from .db import Base, SessionLocal, engine
from .models import DataSource, Incident

random.seed(20261203)
CITY_CATALOG = [
    ("Andhra Pradesh", "Visakhapatnam", "Visakhapatnam", 17.6868, 83.2185, "530001"),
    ("Assam", "Guwahati", "Kamrup Metropolitan", 26.1445, 91.7362, "781001"),
    ("Bihar", "Patna", "Patna", 25.5941, 85.1376, "800001"),
    ("Chhattisgarh", "Raipur", "Raipur", 21.2514, 81.6296, "492001"),
    ("Delhi", "New Delhi", "New Delhi", 28.6139, 77.2090, "110001"),
    ("Goa", "Panaji", "North Goa", 15.4909, 73.8278, "403001"),
    ("Gujarat", "Ahmedabad", "Ahmedabad", 23.0225, 72.5714, "380001"),
    ("Haryana", "Gurugram", "Gurugram", 28.4595, 77.0266, "122001"),
    ("Himachal Pradesh", "Shimla", "Shimla", 31.1048, 77.1734, "171001"),
    ("Jammu and Kashmir", "Srinagar", "Srinagar", 34.0837, 74.7973, "190001"),
    ("Jharkhand", "Ranchi", "Ranchi", 23.3441, 85.3096, "834001"),
    ("Karnataka", "Bengaluru", "Bengaluru Urban", 12.9716, 77.5946, "560001"),
    ("Kerala", "Kochi", "Ernakulam", 9.9312, 76.2673, "682001"),
    ("Madhya Pradesh", "Bhopal", "Bhopal", 23.2599, 77.4126, "462001"),
    ("Maharashtra", "Mumbai", "Mumbai City", 19.0760, 72.8777, "400001"),
    ("Manipur", "Imphal", "Imphal West", 24.8170, 93.9368, "795001"),
    ("Meghalaya", "Shillong", "East Khasi Hills", 25.5788, 91.8933, "793001"),
    ("Odisha", "Bhubaneswar", "Khordha", 20.2961, 85.8245, "751001"),
    ("Punjab", "Amritsar", "Amritsar", 31.6340, 74.8723, "143001"),
    ("Rajasthan", "Jaipur", "Jaipur", 26.9124, 75.7873, "302001"),
    ("Sikkim", "Gangtok", "East Sikkim", 27.3389, 88.6065, "737101"),
    ("Tamil Nadu", "Chennai", "Chennai", 13.0827, 80.2707, "600001"),
    ("Telangana", "Hyderabad", "Hyderabad", 17.3850, 78.4867, "500001"),
    ("Tripura", "Agartala", "West Tripura", 23.8315, 91.2868, "799001"),
    ("Uttar Pradesh", "Lucknow", "Lucknow", 26.8467, 80.9462, "226001"),
    ("Uttar Pradesh", "Meerut", "Meerut", 28.9845, 77.7064, "250001"),
    ("Uttarakhand", "Dehradun", "Dehradun", 30.3165, 78.0322, "248001"),
    ("West Bengal", "Kolkata", "Kolkata", 22.5726, 88.3639, "700001"),
]
LOCALITIES = ["Civil Lines", "Sadar Bazaar", "Station Road", "Central Market", "University Area", "Industrial Area", "Old City", "Ring Road"]
TYPES = ["Waterlogging", "Road Damage", "Garbage Accumulation", "Drainage Blockage", "Tree Fall", "Public Transport Disruption", "Other"]
DEPARTMENTS = {"Waterlogging": "Water Supply and Drainage", "Road Damage": "Public Works Department", "Garbage Accumulation": "Solid Waste Management", "Drainage Blockage": "Water Supply and Drainage", "Tree Fall": "Municipal Corporation", "Public Transport Disruption": "Public Transport", "Other": "Municipal Corporation"}
SEVERITIES = ["Low", "Medium", "High", "Critical"]
STATUSES = ["New", "AI Analysed", "Under Investigation", "Assigned", "In Progress", "Resolved"]
SOURCE_CATALOG = [
    dict(key="synthetic-demo", name="Synthetic India Demo Dataset", category="Incident records", status="Synthetic Demo", integration_method="Local seed", source_url=None, attribution="Project-generated synthetic records across representative Indian cities", record_count=1200, freshness="Local", is_synthetic=True),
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
    for index in range(1200):
        state, city, district, latitude, longitude, pincode = CITY_CATALOG[index % len(CITY_CATALOG)]
        locality = LOCALITIES[index % len(LOCALITIES)]
        incident_type = random.choice(TYPES)
        severity = random.choices(SEVERITIES, weights=[35, 38, 20, 7])[0]
        rainfall = round(random.uniform(0, 110), 1) if incident_type in {"Waterlogging", "Drainage Blockage"} else round(random.uniform(0, 45), 1)
        latitude += random.uniform(-0.035, 0.035)
        longitude += random.uniform(-0.035, 0.035)
        records.append(Incident(incident_id=f"CV-IND-{index + 1:04d}", title=f"{incident_type} reported near {locality}", description=f"Synthetic demo report describing {incident_type.lower()} observed near {locality}, {city}. This record is generated for product testing and does not represent a real civic event.", incident_type=incident_type, state=state, district=district, city=city, locality=locality, pincode=pincode, latitude=round(latitude, 6), longitude=round(longitude, 6), reported_at=now - timedelta(days=random.randrange(30), hours=random.randrange(24), minutes=random.randrange(60)), severity=severity, status=random.choice(STATUSES), confidence=round(random.uniform(0.72, 0.99), 2), department=DEPARTMENTS[incident_type], rainfall_mm=rainfall, is_synthetic=True))
    return records

def main() -> None:
    Base.metadata.create_all(engine)
    with SessionLocal.begin() as db:
        db.execute(delete(Incident)); db.add_all(build_incidents()); ensure_data_sources(db)
    print("Seeded 1,200 deterministic synthetic India incidents across 28 cities.")

if __name__ == "__main__": main()
