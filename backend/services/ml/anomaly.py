from collections import Counter

from sklearn.ensemble import IsolationForest

from apps.incidents.models import Incident


def anomaly_summary(city: str = "Meerut") -> list[dict]:
    rows = list(Incident.objects.filter(city=city))
    by_day = Counter(row.reported_at.date().isoformat() for row in rows)
    dates = sorted(by_day)
    counts = [[by_day[date]] for date in dates]
    if len(counts) < 5:
        return [{"date": date, "count": by_day[date], "anomaly": False, "score": 0} for date in dates]
    model = IsolationForest(contamination="auto", random_state=20261128).fit(counts)
    scores = model.decision_function(counts)
    return [{"date": date, "count": by_day[date], "anomaly": bool(label == -1), "score": round(float(-scores[index]), 4)} for index, (date, label) in enumerate(zip(dates, model.predict(counts)))]
