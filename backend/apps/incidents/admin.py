from django.contrib import admin

from .models import Incident, MLPrediction


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = ("incident_id", "title", "incident_type", "city", "severity", "status", "is_synthetic")
    list_filter = ("incident_type", "severity", "status", "city", "is_synthetic")
    search_fields = ("incident_id", "title", "description", "locality", "city")
    readonly_fields = ("location", "created_at")


@admin.register(MLPrediction)
class MLPredictionAdmin(admin.ModelAdmin):
    list_display = ("incident", "model_name", "predicted_category", "confidence", "created_at")
    list_filter = ("model_name", "predicted_category")
