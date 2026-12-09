from types import SimpleNamespace
from pathlib import Path

import pytest

from services.ml.model_evaluation import EvaluationConfig, evaluate_records


def records():
    values = []
    for label, phrase in (("Road Damage", "pothole road"), ("Waterlogging", "flooded water"), ("Tree Fall", "fallen tree")):
        for index in range(6):
            values.append(SimpleNamespace(title=f"{phrase} {index}", description=f"report about {phrase}", incident_type=label, is_synthetic=True))
    return values


def test_evaluation_is_stratified_and_reproducible():
    config = EvaluationConfig(test_size=0.33, random_state=17)
    output_dir = Path(__file__).resolve().parents[1] / "runtime" / "test-model-evaluation"
    first = evaluate_records(records(), config=config, output_dir=output_dir)
    second = evaluate_records(records(), config=config)

    assert first["metrics"] == second["metrics"]
    assert first["confusion_matrix"] == second["confusion_matrix"]
    assert first["dataset"]["train_records"] == 12
    assert first["dataset"]["test_records"] == 6
    assert all(item["test_support"] == 2 for item in first["class_wise_performance"])
    assert (output_dir / "evaluation.json").exists()
    assert (output_dir / "evaluation_report.md").exists()
    assert (output_dir / "confusion_matrix.png").exists()


def test_evaluation_rejects_singleton_class_for_stratification():
    rows = records() + [SimpleNamespace(title="garbage", description="garbage", incident_type="Garbage Accumulation", is_synthetic=True)]
    with pytest.raises(ValueError, match="at least two incidents"):
        evaluate_records(rows)
