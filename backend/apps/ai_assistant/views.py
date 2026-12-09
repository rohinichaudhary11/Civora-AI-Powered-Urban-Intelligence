from rest_framework.response import Response
from rest_framework.views import APIView

from services.agentic_ai.investigation import decide_run, start_investigation

from .models import AgentExecutionLog, AgentRun
from .serializers import AgentLogSerializer, AgentRunRequestSerializer, AgentRunSerializer, ApprovalDecisionSerializer


class AgentRunCreateView(APIView):
    def post(self, request):
        serializer = AgentRunRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            return Response(AgentRunSerializer(start_investigation(**serializer.validated_data)).data, status=201)
        except ValueError as error:
            return Response({"detail": str(error)}, status=404)


class AgentRunDetailView(APIView):
    def get(self, request, run_id):
        run = AgentRun.objects.filter(id=run_id).first()
        return Response(AgentRunSerializer(run).data) if run else Response({"detail": "Agent run not found"}, status=404)


class AgentRunLogsView(APIView):
    def get(self, request, run_id):
        if not AgentRun.objects.filter(id=run_id).exists():
            return Response([], status=200)
        return Response(AgentLogSerializer(AgentExecutionLog.objects.filter(run_id=run_id).order_by("created_at"), many=True).data)


class AgentApprovalView(APIView):
    def post(self, request, run_id):
        serializer = ApprovalDecisionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            return Response(AgentRunSerializer(decide_run(run_id, **serializer.validated_data)).data)
        except ValueError as error:
            return Response({"detail": str(error)}, status=404)
