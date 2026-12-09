from django.db import models

from apps.accounts.models import User


class Complaint(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    complaint_number = models.CharField(max_length=40, unique=True)
    citizen = models.ForeignKey(User, db_column="citizen_id", on_delete=models.CASCADE, related_name="complaints")
    category = models.CharField(max_length=80)
    description = models.TextField()
    latitude = models.FloatField(null=True)
    longitude = models.FloatField(null=True)
    status = models.CharField(max_length=30, default="Submitted")
    internal_remarks = models.TextField(null=True)
    assigned_department = models.CharField(max_length=120, null=True)
    created_at = models.DateTimeField(null=True)
    updated_at = models.DateTimeField(null=True)

    class Meta:
        managed = False
        db_table = "complaints"


class ComplaintAttachment(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    complaint = models.ForeignKey(Complaint, db_column="complaint_id", on_delete=models.CASCADE, related_name="attachments")
    original_name = models.CharField(max_length=255)
    stored_path = models.CharField(max_length=500)
    content_type = models.CharField(max_length=100)
    size_bytes = models.IntegerField()
    created_at = models.DateTimeField(null=True)

    class Meta:
        managed = False
        db_table = "complaint_attachments"
