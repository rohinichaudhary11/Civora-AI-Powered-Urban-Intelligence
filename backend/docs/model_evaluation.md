# Incident classifier evaluation

The evaluator in [`app/model_evaluation.py`](../app/model_evaluation.py) measures Civora's existing `tfidf-logistic-incident-classifier` without changing its model configuration.

## Evaluation protocol

1. Incident text is the existing `title + description` input.
2. Labels are the existing `incident_type` values.
3. Records are split once with a fixed random state (`20261128`) and stratification.
4. A scikit-learn `Pipeline` fits TF-IDF and Logistic Regression on the training partition only. The test partition is transformed only after fitting, preventing vocabulary/IDF leakage.
5. The held-out predictions produce accuracy, precision, recall, F1-score, a confusion matrix, the full classification report, and class-wise analysis.

The production model remains `class_weight=None`, matching [`app/ml.py`](../app/ml.py). Class imbalance is handled in the evaluation by requiring a valid stratified split and reporting both macro and weighted averages. Macro metrics give every category equal influence; weighted metrics account for the number of examples in each category. The minority/majority counts and imbalance ratio are included in the output.

## Metrics

- **Accuracy** is the fraction of held-out incidents predicted correctly.
- **Precision** is the fraction of predictions for a class that are correct.
- **Recall** is the fraction of true incidents in a class that were found.
- **F1-score** is the harmonic mean of precision and recall.
- **Macro averages** average classes equally, which makes minority-class weakness visible.
- **Weighted averages** weight each class by its support.
- **Confusion matrix** has actual classes as rows and predicted classes as columns.

## Run and export

From `backend/`, after the configured PostgreSQL database is available:

```powershell
..\.venv\Scripts\python.exe -m app.model_evaluation --output-dir runtime\evaluation
```

The command writes `evaluation.json`, `class_performance.csv`, `evaluation_report.md`, and `confusion_matrix.png`. Synthetic seeded data is explicitly marked in the output and must not be treated as production validation.
