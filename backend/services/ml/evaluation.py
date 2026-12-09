from services.ml.model_evaluation import evaluate_records

from apps.incidents.models import Incident


def evaluate_incidents(output_dir=None):
    return evaluate_records(Incident.objects.order_by("id"), output_dir=output_dir)
