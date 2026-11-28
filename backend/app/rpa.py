from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import select
from sqlalchemy.orm import Session
from .models import Incident, PortalAction

def run_playwright_workflow(base_url: str, incident_id: str, action_type: str = "create-work-order") -> dict:
    """Drive the local municipal portal form; browser installation is deployment-specific."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            page.set_default_timeout(30_000)
            page.goto(f"{base_url.rstrip('/')}/api/v1/rpa/portal", wait_until="domcontentloaded", timeout=30_000)
            page.get_by_label("Incident ID").fill(incident_id)
            page.get_by_label("Action type").fill(action_type)
            page.get_by_role("button", name="Submit action").click()
            reference = page.locator("[data-portal-reference]").get_attribute("data-portal-reference")
            return {"incident_id": incident_id, "action_type": action_type, "portal_reference": reference, "status": "submitted"}
        finally:
            browser.close()

def create_portal_action(db: Session, incident_id: str, action_type: str, payload: dict, run_id: str | None = None) -> PortalAction:
    incident = db.scalar(select(Incident).where(Incident.incident_id == incident_id))
    if incident is None: raise ValueError("Incident not found")
    action = PortalAction(run_id=run_id, incident_id=incident_id, action_type=action_type, portal_reference=f"MP-{datetime.now(timezone.utc):%Y%m%d}-{str(uuid4())[:8].upper()}", status="submitted", payload={"incident": incident_id, **payload})
    db.add(action); db.commit(); db.refresh(action)
    return action
