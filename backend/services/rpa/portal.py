from datetime import datetime, timezone
from uuid import uuid4

from apps.ai_assistant.models import PortalAction
from apps.incidents.models import Incident


def create_portal_action(incident_id, action_type, payload=None, run_id=None):
    if not Incident.objects.filter(incident_id=incident_id).exists():
        raise ValueError("Incident not found")
    return PortalAction.objects.create(id=str(uuid4()), run_id=run_id, incident_id=incident_id, action_type=action_type, portal_reference=f"MP-{datetime.now(timezone.utc):%Y%m%d}-{str(uuid4())[:8].upper()}", status="submitted", payload={"incident": incident_id, **(payload or {})}, created_at=datetime.now(timezone.utc))
