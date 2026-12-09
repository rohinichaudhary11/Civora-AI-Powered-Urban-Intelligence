from uuid import uuid4

from django.db import transaction
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from apps.incidents.models import Incident, MLPrediction

MODEL_NAME = "tfidf-logistic-incident-classifier"
MODEL_VERSION = "0.1.0"
RANDOM_STATE = 20261128


def classify_incident(incident: Incident) -> MLPrediction:
    rows = list(Incident.objects.order_by("id"))
    if len({row.incident_type for row in rows}) < 2:
        raise ValueError("At least two incident categories are required for classification")
    texts = [f"{row.title} {row.description}" for row in rows]
    labels = [row.incident_type for row in rows]
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1, sublinear_tf=True)
    matrix = vectorizer.fit_transform(texts)
    model = LogisticRegression(max_iter=500, solver="liblinear", random_state=RANDOM_STATE)
    model.fit(matrix, labels)
    probabilities = model.predict_proba(vectorizer.transform([f"{incident.title} {incident.description}"]))[0]
    ranked = probabilities.argsort()[::-1][:3]
    alternatives = [{"category": model.classes_[index], "confidence": round(float(probabilities[index]), 4)} for index in ranked]
    with transaction.atomic():
        return MLPrediction.objects.create(
            id=str(uuid4()),
            incident=incident,
            model_name=MODEL_NAME,
            model_version=MODEL_VERSION,
            predicted_category=alternatives[0]["category"],
            confidence=alternatives[0]["confidence"],
            alternatives=alternatives,
            is_synthetic_training=all(row.is_synthetic for row in rows),
        )
