"""Leakage-safe evaluation for Civora's existing incident classifier.

The production classifier in :mod:`app.ml` uses word and bigram TF-IDF followed
by Logistic Regression.  This module evaluates that same configuration on a
reproducible, stratified holdout.  The vectorizer is inside a Pipeline so its
vocabulary and IDF weights are learned from the training partition only.

Metrics are calculated with both macro and weighted averaging.  Macro averages
give every incident category equal influence, while weighted averages reflect
the observed class distribution.  This is useful for Civora's imbalanced
incident categories without changing the production model configuration.
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Sequence

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

MODEL_NAME = "tfidf-logistic-incident-classifier"
MODEL_VERSION = "0.1.0"
RANDOM_STATE = 20261128


@dataclass(frozen=True)
class EvaluationConfig:
    """Parameters that make a run reproducible and auditable."""

    test_size: float = 0.2
    random_state: int = RANDOM_STATE
    stratified: bool = True


def build_model(random_state: int = RANDOM_STATE) -> Pipeline:
    """Build the existing TF-IDF + Logistic Regression model unchanged."""

    return Pipeline(
        [
            (
                "tfidf",
                TfidfVectorizer(ngram_range=(1, 2), min_df=1, sublinear_tf=True),
            ),
            (
                "classifier",
                LogisticRegression(
                    max_iter=500,
                    solver="liblinear",
                    random_state=random_state,
                ),
            ),
        ]
    )


def _text(row: Any) -> str:
    return f"{row.title} {row.description}"


def _rounded(value: float) -> float:
    return round(float(value), 6)


def _validate_dataset(labels: Sequence[str]) -> None:
    counts = Counter(labels)
    if len(labels) < 2:
        raise ValueError("At least two labelled incidents are required for evaluation")
    if len(counts) < 2:
        raise ValueError("At least two incident categories are required for evaluation")
    if min(counts.values()) < 2:
        raise ValueError(
            "Stratified evaluation requires at least two incidents in every category"
        )


def evaluate_records(
    rows: Iterable[Any],
    *,
    config: EvaluationConfig = EvaluationConfig(),
    output_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Evaluate labelled incident records and optionally export the results.

    ``rows`` can be SQLAlchemy ``Incident`` objects or any objects with
    ``title``, ``description``, ``incident_type``, and optional
    ``is_synthetic`` attributes.  The returned values contain only JSON-safe
    types, making the result suitable for the existing API endpoint.
    """

    records = list(rows)
    texts = [_text(row) for row in records]
    labels = [str(row.incident_type) for row in records]
    _validate_dataset(labels)

    classes = sorted(set(labels))
    class_counts = Counter(labels)
    train_texts, test_texts, train_labels, test_labels = train_test_split(
        texts,
        labels,
        test_size=config.test_size,
        random_state=config.random_state,
        stratify=labels if config.stratified else None,
    )

    model = build_model(config.random_state)
    model.fit(train_texts, train_labels)
    predictions = model.predict(test_texts)

    report = classification_report(
        test_labels,
        predictions,
        labels=classes,
        target_names=classes,
        output_dict=True,
        zero_division=0,
    )
    matrix = confusion_matrix(test_labels, predictions, labels=classes)

    class_analysis = []
    for label in classes:
        item = report[label]
        class_analysis.append(
            {
                "class": label,
                "support": int(item["support"]),
                "train_support": int(Counter(train_labels)[label]),
                "test_support": int(Counter(test_labels)[label]),
                "predicted_count": int(sum(prediction == label for prediction in predictions)),
                "precision": _rounded(item["precision"]),
                "recall": _rounded(item["recall"]),
                "f1_score": _rounded(item["f1-score"]),
            }
        )

    result: dict[str, Any] = {
        "model_name": MODEL_NAME,
        "model_version": MODEL_VERSION,
        "evaluation_type": "stratified holdout test-set evaluation",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "dataset": {
            "total_records": len(records),
            "train_records": len(train_labels),
            "test_records": len(test_labels),
            "classes": classes,
            "class_distribution": dict(sorted(class_counts.items())),
            "synthetic_training_data": all(
                bool(getattr(row, "is_synthetic", False)) for row in records
            ),
        },
        "reproducibility": {
            "test_size": config.test_size,
            "random_state": config.random_state,
            "stratified": config.stratified,
            "split_note": "TF-IDF is fitted inside the pipeline on training records only.",
        },
        "metrics": {
            "accuracy": _rounded(accuracy_score(test_labels, predictions)),
            "precision_macro": _rounded(
                precision_score(test_labels, predictions, labels=classes, average="macro", zero_division=0)
            ),
            "precision_weighted": _rounded(
                precision_score(test_labels, predictions, labels=classes, average="weighted", zero_division=0)
            ),
            "recall_macro": _rounded(
                recall_score(test_labels, predictions, labels=classes, average="macro", zero_division=0)
            ),
            "recall_weighted": _rounded(
                recall_score(test_labels, predictions, labels=classes, average="weighted", zero_division=0)
            ),
            "f1_macro": _rounded(
                f1_score(test_labels, predictions, labels=classes, average="macro", zero_division=0)
            ),
            "f1_weighted": _rounded(
                f1_score(test_labels, predictions, labels=classes, average="weighted", zero_division=0)
            ),
        },
        "confusion_matrix": {
            "labels": classes,
            "rows_are_actual_columns_are_predicted": True,
            "values": matrix.tolist(),
        },
        "classification_report": {
            key: {
                metric: _rounded(value) if isinstance(value, float) else int(value)
                for metric, value in value_dict.items()
            }
            if isinstance(value_dict, dict)
            else _rounded(value_dict)
            for key, value_dict in report.items()
        },
        "class_wise_performance": class_analysis,
        "imbalance_analysis": {
            "minority_class": min(class_counts, key=class_counts.get),
            "majority_class": max(class_counts, key=class_counts.get),
            "imbalance_ratio_majority_to_minority": _rounded(
                max(class_counts.values()) / min(class_counts.values())
            ),
            "handling": "Stratified split plus macro and weighted metrics; production class_weight remains unchanged (None).",
        },
        "limitations": [
            "A single holdout is an estimate, not a confidence interval or production guarantee.",
            "The seeded Civora dataset is synthetic when the dataset flag says so; real labelled incidents are needed before deployment decisions.",
            "No production model replacement or hyperparameter change is made by this evaluator.",
        ],
    }

    if output_dir is not None:
        export_evaluation(result, output_dir)
    return result


def export_evaluation(result: dict[str, Any], output_dir: str | Path) -> dict[str, str]:
    """Write JSON, CSV, Markdown, and PNG evaluation artifacts."""

    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    json_path = output / "evaluation.json"
    csv_path = output / "class_performance.csv"
    report_path = output / "evaluation_report.md"
    matrix_path = output / "confusion_matrix.png"

    json_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    with csv_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=result["class_wise_performance"][0].keys())
        writer.writeheader()
        writer.writerows(result["class_wise_performance"])
    report_path.write_text(render_markdown_report(result), encoding="utf-8")
    render_confusion_matrix(result["confusion_matrix"]["values"], result["confusion_matrix"]["labels"], matrix_path)
    return {
        "json": str(json_path),
        "csv": str(csv_path),
        "markdown": str(report_path),
        "confusion_matrix": str(matrix_path),
    }


def render_markdown_report(result: dict[str, Any]) -> str:
    """Render a readable report from measured values, without inventing any."""

    metrics = result["metrics"]
    dataset = result["dataset"]
    lines = [
        "# Civora Logistic Regression evaluation",
        "",
        f"- Model: `{result['model_name']}` `{result['model_version']}`",
        f"- Evaluation: {result['evaluation_type']}",
        f"- Generated: {result['generated_at']}",
        "",
        "## Dataset and protocol",
        "",
        f"{dataset['total_records']} records were evaluated using {dataset['train_records']} training records and {dataset['test_records']} held-out test records.",
        f"The split is stratified: `{result['reproducibility']['stratified']}` with random state `{result['reproducibility']['random_state']}` and test size `{result['reproducibility']['test_size']}`.",
        "TF-IDF vocabulary and IDF weights are fitted only on the training partition through a scikit-learn Pipeline.",
        "",
        "## Overall metrics",
        "",
        "| Metric | Value |",
        "| --- | ---: |",
        f"| Accuracy | {metrics['accuracy']:.4f} |",
        f"| Precision (macro) | {metrics['precision_macro']:.4f} |",
        f"| Precision (weighted) | {metrics['precision_weighted']:.4f} |",
        f"| Recall (macro) | {metrics['recall_macro']:.4f} |",
        f"| Recall (weighted) | {metrics['recall_weighted']:.4f} |",
        f"| F1-score (macro) | {metrics['f1_macro']:.4f} |",
        f"| F1-score (weighted) | {metrics['f1_weighted']:.4f} |",
        "",
        "## Class-wise performance",
        "",
        "| Class | Test support | Precision | Recall | F1-score |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for item in result["class_wise_performance"]:
        lines.append(
            f"| {item['class']} | {item['test_support']} | {item['precision']:.4f} | {item['recall']:.4f} | {item['f1_score']:.4f} |"
        )
    lines += [
        "",
        "## Confusion matrix",
        "",
        "Rows are actual classes and columns are predicted classes. See `confusion_matrix.png` for the visualisation.",
        "",
        "## Metric guide",
        "",
        "- **Accuracy**: fraction of held-out incidents classified correctly.",
        "- **Precision**: of incidents predicted as a class, fraction that truly belong to that class.",
        "- **Recall**: of incidents truly in a class, fraction the model finds.",
        "- **F1-score**: harmonic mean of precision and recall; it is low when either is low.",
        "- **Macro average**: average across classes, giving minority classes equal weight.",
        "- **Weighted average**: average weighted by class support, useful alongside macro values when categories are imbalanced.",
        "",
        "## Caveats",
        "",
    ]
    lines.extend(f"- {limitation}" for limitation in result["limitations"])
    return "\n".join(lines) + "\n"


def render_confusion_matrix(values: list[list[int]], labels: list[str], path: str | Path) -> None:
    """Render a readable PNG confusion matrix using Pillow only."""

    from PIL import Image, ImageDraw, ImageFont

    cell = 88
    left, top, right, bottom = 190, 100, 35, 45
    width = left + len(labels) * cell + right
    height = top + len(labels) * cell + bottom
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default()
    maximum = max((max(row) for row in values), default=0)
    draw.text((left, 20), "Confusion matrix — actual rows / predicted columns", fill="black", font=font)
    for index, label in enumerate(labels):
        x = left + index * cell + cell // 2
        draw.text((x, top - 30), label[:14], fill="black", anchor="mm", font=font)
        y = top + index * cell + cell // 2
        draw.text((left - 12, y), label[:20], fill="black", anchor="rm", font=font)
    for row_index, row in enumerate(values):
        for col_index, value in enumerate(row):
            x0, y0 = left + col_index * cell, top + row_index * cell
            intensity = 255 if maximum == 0 else int(255 - (value / maximum) * 180)
            draw.rectangle((x0, y0, x0 + cell, y0 + cell), fill=(intensity, 220, 255), outline=(80, 80, 80))
            draw.text((x0 + cell // 2, y0 + cell // 2), str(value), fill="black", anchor="mm", font=font)
    draw.text((left + len(labels) * cell // 2, height - 18), "Predicted class", fill="black", anchor="mm", font=font)
    image.save(path)


def evaluate_database(db: Any, output_dir: str | Path | None = None) -> dict[str, Any]:
    """Evaluate the existing database-backed Incident dataset."""

    from sqlalchemy import select

    from .models import Incident

    rows = list(db.scalars(select(Incident).order_by(Incident.id)).all())
    return evaluate_records(rows, output_dir=output_dir)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", default="runtime/evaluation", help="Directory for evaluation artifacts")
    args = parser.parse_args()
    from .db import SessionLocal

    with SessionLocal() as db:
        paths = export_evaluation(evaluate_database(db), args.output_dir)
    print(json.dumps(paths, indent=2))


if __name__ == "__main__":
    main()
