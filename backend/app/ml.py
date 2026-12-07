from datetime import timedelta
from math import asin, cos, radians, sin, sqrt
from geoalchemy2 import Geography
from sqlalchemy import and_, cast, func, or_, select
from sqlalchemy.orm import Session
from .models import Incident, MLPrediction

MODEL_NAME = "tfidf-logistic-incident-classifier"
MODEL_VERSION = "0.1.0"

def _distance_km(first: Incident, second: Incident) -> float:
    lat1, lat2 = radians(first.latitude), radians(second.latitude)
    dlat, dlon = lat2 - lat1, radians(second.longitude - first.longitude)
    value = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 6371 * 2 * asin(sqrt(value))

def classify_incident(db: Session, incident: Incident) -> MLPrediction:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    rows = list(db.scalars(select(Incident).order_by(Incident.id)).all())
    texts = [f"{row.title} {row.description}" for row in rows]
    labels = [row.incident_type for row in rows]
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1, sublinear_tf=True)
    matrix = vectorizer.fit_transform(texts)
    model = LogisticRegression(max_iter=500, solver="liblinear", random_state=20261128)
    model.fit(matrix, labels)
    probabilities = model.predict_proba(vectorizer.transform([f"{incident.title} {incident.description}"]))[0]
    ranked = probabilities.argsort()[::-1][:3]
    alternatives = [{"category": model.classes_[index], "confidence": round(float(probabilities[index]), 4)} for index in ranked]
    prediction = MLPrediction(incident_id=incident.id, model_name=MODEL_NAME, model_version=MODEL_VERSION, predicted_category=alternatives[0]["category"], confidence=alternatives[0]["confidence"], alternatives=alternatives, is_synthetic_training=all(row.is_synthetic for row in rows))
    db.add(prediction); db.commit(); db.refresh(prediction)
    return prediction

def duplicate_candidates(db: Session, incident: Incident, limit: int = 5) -> list[dict]:
    from sklearn.feature_extraction.text import TfidfVectorizer
    time_window = Incident.reported_at.between(incident.reported_at - timedelta(days=3), incident.reported_at + timedelta(days=3))
    latitude_delta = 2 / 111
    longitude_delta = 2 / (111 * max(cos(radians(incident.latitude)), 0.1))
    point = cast(func.ST_SetSRID(func.ST_MakePoint(incident.longitude, incident.latitude), 4326), Geography(geometry_type="POINT", srid=4326))
    spatial_match = func.ST_DWithin(Incident.location, point, 2000)
    legacy_spatial_match = and_(
        Incident.location.is_(None),
        Incident.latitude.between(incident.latitude - latitude_delta, incident.latitude + latitude_delta),
        Incident.longitude.between(incident.longitude - longitude_delta, incident.longitude + longitude_delta),
    )
    candidate_query = select(Incident).where(Incident.id != incident.id, time_window, or_(spatial_match, legacy_spatial_match))
    rows = [row for row in db.scalars(candidate_query).all()]
    if not rows: return []
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
    matrix = vectorizer.fit_transform([f"{incident.title} {incident.description}"] + [f"{row.title} {row.description}" for row in rows])
    similarities = (matrix[1:] @ matrix[0].T).toarray().ravel()
    results = []
    for index, row in enumerate(rows):
        distance = _distance_km(incident, row)
        time_gap = abs(incident.reported_at - row.reported_at)
        same_type = incident.incident_type == row.incident_type
        if similarities[index] >= 0.18 and distance <= 2.0 and time_gap <= timedelta(days=3):
            results.append({"incident_id": row.incident_id, "similarity": round(float(similarities[index]), 4), "distance_km": round(distance, 3), "time_gap_hours": round(time_gap.total_seconds() / 3600, 1), "same_category": same_type, "reason": "Text similarity, proximity, and reporting time window align."})
    return sorted(results, key=lambda item: item["similarity"], reverse=True)[:limit]

def risk_assessment(incident: Incident, locality_count: int) -> dict:
    severity_score = {"Low": .2, "Medium": .45, "High": .72, "Critical": .95}.get(incident.severity, .2)
    rainfall_score = min(incident.rainfall_mm / 100, 1.0)
    recurrence_score = min(locality_count / 100, 1.0)
    score = round(min(.55 * severity_score + .25 * rainfall_score + .20 * recurrence_score, 1), 4)
    category = "Critical" if score >= .8 else "High" if score >= .6 else "Moderate" if score >= .35 else "Low"
    factors = [{"factor": "Severity", "contribution": round(.55 * severity_score, 4)}, {"factor": "Rainfall", "contribution": round(.25 * rainfall_score, 4)}, {"factor": "Locality frequency", "contribution": round(.20 * recurrence_score, 4)}]
    return {"risk_category": category, "risk_score": score, "factors": factors, "method": "Explainable baseline; not a calibrated probability.", "is_synthetic_data": incident.is_synthetic}

def anomaly_summary(db: Session, city: str = "Meerut") -> list[dict]:
    from sklearn.ensemble import IsolationForest
    rows = list(db.scalars(select(Incident).where(Incident.city == city)).all())
    by_day: dict[str, int] = {}
    for row in rows: by_day[row.reported_at.date().isoformat()] = by_day.get(row.reported_at.date().isoformat(), 0) + 1
    dates = sorted(by_day)
    counts = [[by_day[date]] for date in dates]
    if len(counts) < 5: return [{"date": date, "count": by_day[date], "anomaly": False, "score": 0} for date in dates]
    model = IsolationForest(contamination="auto", random_state=20261128).fit(counts)
    scores = model.decision_function(counts)
    return [{"date": date, "count": by_day[date], "anomaly": bool(label == -1), "score": round(float(-scores[index]), 4)} for index, (date, label) in enumerate(zip(dates, model.predict(counts)))]

def evaluation_metrics(db: Session) -> dict:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import accuracy_score, classification_report
    rows = list(db.scalars(select(Incident).order_by(Incident.id)).all())
    texts = [f"{row.title} {row.description}" for row in rows]
    labels = [row.incident_type for row in rows]
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
    matrix = vectorizer.fit_transform(texts)
    model = LogisticRegression(max_iter=500, solver="liblinear", random_state=20261128)
    model.fit(matrix, labels)
    predicted = model.predict(matrix)
    report = classification_report(labels, predicted, output_dict=True, zero_division=0)
    return {"model_name": MODEL_NAME, "model_version": MODEL_VERSION, "evaluation_type": "training-set diagnostic", "accuracy": round(float(accuracy_score(labels, predicted)), 4), "macro_f1": round(float(report["macro avg"]["f1-score"]), 4), "classes": sorted(set(labels)), "synthetic_training_data": all(row.is_synthetic for row in rows), "limitation": "Training-set metrics are optimistic; collect labelled real-world data before production use."}
