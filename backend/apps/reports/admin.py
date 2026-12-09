from django.contrib import admin

from .models import Complaint, ComplaintAttachment


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ("complaint_number", "category", "status", "citizen", "created_at")
    list_filter = ("category", "status")
    search_fields = ("complaint_number", "description", "citizen__email")


@admin.register(ComplaintAttachment)
class ComplaintAttachmentAdmin(admin.ModelAdmin):
    list_display = ("complaint", "original_name", "content_type", "size_bytes", "created_at")
