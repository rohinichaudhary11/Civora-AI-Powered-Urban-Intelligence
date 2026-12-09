from datetime import timedelta
from math import asin, cos, radians, sin, sqrt

from sklearn.feature_extraction.text import TfidfVectorizer

from apps.incidents.models import Incident


def distance_km(first_lat, first_lon, second_lat, second_lon):
    lat1, lat2 = radians(first_lat), radians(second_lat)
    dlat, dlon = lat2 - lat1, radians(second_lon - first_lon)
    value = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 6371 * 2 * asin(sqrt(value))


def duplicate_candidates(incident: Incident, limit: int = 5) -> list[dict]:
    rows = list(Incident.objects.exclude(id=incident.id).filter(reported_at__range=(incident.reported_at - timedelta(days=3), incident.reported_at + timedelta(days=3))))
    if not rows:
        return []
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
    matrix = vectorizer.fit_transform([f"{incident.title} {incident.description}"] + [f"{row.title} {row.description}" for row in rows])
    similarities = (matrix[1:] @ matrix[0].T).toarray().ravel()
    results = []
    for index, row in enumerate(rows):
        distance = distance_km(incident.latitude, incident.longitude, row.latitude, row.longitude)
        time_gap = abs(incident.reported_at - row.reported_at)
        if similarities[index] >= 0.18 and distance <= 2.0 and time_gap <= timedelta(days=3):
            results.append({"incident_id": row.incident_id, "similarity": round(float(similarities[index]), 4), "distance_km": round(distance, 3), "time_gap_hours": round(time_gap.total_seconds() / 3600, 1), "same_category": incident.incident_type == row.incident_type, "reason": "Text similarity, proximity, and reporting time window align."})
    return sorted(results, key=lambda item: item["similarity"], reverse=True)[:limit]
