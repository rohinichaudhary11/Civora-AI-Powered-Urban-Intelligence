from django.contrib import admin

from .models import AgentExecutionLog, AgentRun, ApprovalRequest, PortalAction


@admin.register(AgentRun)
class AgentRunAdmin(admin.ModelAdmin):
    list_display = ("id", "workflow", "status", "requires_approval", "created_at", "completed_at")
    list_filter = ("workflow", "status", "requires_approval")


admin.site.register((AgentExecutionLog, ApprovalRequest, PortalAction))
