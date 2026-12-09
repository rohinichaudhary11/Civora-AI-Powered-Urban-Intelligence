from django.urls import path

from .views import AgentApprovalView, AgentRunCreateView, AgentRunDetailView, AgentRunLogsView

urlpatterns = [
    path("agents/runs", AgentRunCreateView.as_view(), name="agent-run-create"),
    path("agents/runs/<str:run_id>", AgentRunDetailView.as_view(), name="agent-run-detail"),
    path("agents/runs/<str:run_id>/logs", AgentRunLogsView.as_view(), name="agent-run-logs"),
    path("agents/runs/<str:run_id>/approval", AgentApprovalView.as_view(), name="agent-run-approval"),
]
