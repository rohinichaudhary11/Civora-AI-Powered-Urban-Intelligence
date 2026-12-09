from django.conf import settings
from django.db import models

if settings.USE_GEODJANGO:
    from django.contrib.gis.db.models import PointField
else:
    PointField = models.TextField


class Incident(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    incident_id = models.CharField(max_length=32, unique=True)
    title = models.CharField(max_length=180)
    description = models.TextField()
    incident_type = models.CharField(max_length=40)
    state = models.CharField(max_length=80, default="Uttar Pradesh")
    district = models.CharField(max_length=80, default="Meerut")
    city = models.CharField(max_length=80, default="Meerut")
    locality = models.CharField(max_length=100)
    pincode = models.CharField(max_length=6)
    latitude = models.FloatField()
    longitude = models.FloatField()
    location = PointField(srid=4326, geography=True, null=True) if settings.USE_GEODJANGO else PointField(null=True)
    reported_at = models.DateTimeField()
    severity = models.CharField(max_length=20)
    status = models.CharField(max_length=30, default="New")
    source = models.CharField(max_length=50, default="Synthetic Demo Dataset")
    confidence = models.FloatField()
    department = models.CharField(max_length=80)
    rainfall_mm = models.FloatField(default=0)
    duplicate_group_id = models.CharField(max_length=36, null=True)
    is_synthetic = models.BooleanField(default=True)
    created_at = models.DateTimeField(null=True)

    class Meta:
        managed = False
        db_table = "incidents"


class MLPrediction(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    incident = models.ForeignKey(Incident, db_column="incident_id", on_delete=models.CASCADE, related_name="predictions")
    model_name = models.CharField(max_length=80)
    model_version = models.CharField(max_length=30)
    predicted_category = models.CharField(max_length=40)
    confidence = models.FloatField()
    alternatives = models.JSONField(default=list)
    is_synthetic_training = models.BooleanField(default=True)
    created_at = models.DateTimeField(null=True)

    class Meta:
        managed = False
        db_table = "ml_predictions"
