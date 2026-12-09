from django.db import models


class DataSource(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    key = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=50)
    status = models.CharField(max_length=30)
    integration_method = models.CharField(max_length=80)
    source_url = models.CharField(max_length=255, null=True)
    attribution = models.TextField(null=True)
    record_count = models.IntegerField(default=0)
    freshness = models.CharField(max_length=40)
    last_sync_at = models.DateTimeField(null=True)
    enabled = models.BooleanField(default=True)
    is_synthetic = models.BooleanField(default=False)
    created_at = models.DateTimeField(null=True)

    class Meta:
        managed = False
        db_table = "data_sources"


class DataSyncLog(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    data_source = models.ForeignKey(DataSource, db_column="data_source_id", on_delete=models.CASCADE, related_name="sync_logs")
    started_at = models.DateTimeField(null=True)
    completed_at = models.DateTimeField(null=True)
    status = models.CharField(max_length=30)
    records_seen = models.IntegerField(default=0)
    message = models.TextField()

    class Meta:
        managed = False
        db_table = "data_sync_logs"


class Organisation(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    organisation_name = models.CharField(max_length=160, unique=True)
    organisation_type = models.CharField(max_length=80)

    class Meta:
        managed = False
        db_table = "organisations"


class Department(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    department_name = models.CharField(max_length=120)
    organisation = models.ForeignKey(Organisation, db_column="organisation_id", null=True, on_delete=models.SET_NULL, related_name="departments")

    class Meta:
        managed = False
        db_table = "departments"


class City(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    city_name = models.CharField(max_length=100, unique=True)
    state = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = "cities"


class Ward(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    ward_number = models.CharField(max_length=30)
    ward_name = models.CharField(max_length=100)
    city = models.ForeignKey(City, db_column="city_id", on_delete=models.CASCADE, related_name="wards")

    class Meta:
        managed = False
        db_table = "wards"
