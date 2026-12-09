from django.contrib import admin

from .models import City, DataSource, DataSyncLog, Department, Organisation, Ward


@admin.register(DataSource)
class DataSourceAdmin(admin.ModelAdmin):
    list_display = ("key", "name", "status", "record_count", "freshness", "enabled")
    list_filter = ("status", "enabled", "is_synthetic")
    search_fields = ("key", "name", "category")


@admin.register(DataSyncLog)
class DataSyncLogAdmin(admin.ModelAdmin):
    list_display = ("data_source", "status", "records_seen", "started_at", "completed_at")
    list_filter = ("status",)


admin.site.register((Organisation, Department, City, Ward))
