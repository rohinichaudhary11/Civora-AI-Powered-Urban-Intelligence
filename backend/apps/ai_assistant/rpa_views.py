from django.http import HttpResponse
from rest_framework.response import Response
from rest_framework.views import APIView

from services.rpa.portal import create_portal_action

from .models import PortalAction


class PortalActionCreateView(APIView):
    def post(self, request):
        try:
            action = create_portal_action(request.data.get("incident_id"), request.data.get("action_type", "create-work-order"), request.data.get("payload", {}))
        except ValueError as error:
            return Response({"detail": str(error)}, status=404)
        return Response({"id": action.id, "incident_id": action.incident_id, "action_type": action.action_type, "portal_reference": action.portal_reference, "status": action.status, "payload": action.payload, "created_at": action.created_at}, status=201)


class PortalActionListView(APIView):
    def get(self, request):
        rows = PortalAction.objects.order_by("-created_at")[:100]
        return Response([{"id": row.id, "incident_id": row.incident_id, "action_type": row.action_type, "portal_reference": row.portal_reference, "status": row.status, "payload": row.payload, "created_at": row.created_at} for row in rows])


def simulated_portal(request):
    if request.method == "GET":
        return HttpResponse("<!doctype html><html><body><h1>Municipal Action Portal</h1><form method='post'><label>Incident ID<input aria-label='Incident ID' name='incident_id'></label><label>Action type<input aria-label='Action type' name='action_type' value='create-work-order'></label><button type='submit'>Submit action</button></form></body></html>")
    try:
        action = create_portal_action(request.POST.get("incident_id"), request.POST.get("action_type", "create-work-order"), {})
    except ValueError as error:
        return HttpResponse(str(error), status=404)
    return HttpResponse(f"<html><body><h1>Action submitted</h1><div data-portal-reference='{action.portal_reference}'>{action.portal_reference}</div></body></html>")
