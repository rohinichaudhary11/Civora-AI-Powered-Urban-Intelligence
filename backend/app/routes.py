from datetime import datetime, timedelta, timezone
from math import cos, radians
from pathlib import Path
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import HTMLResponse, PlainTextResponse, Response
from geoalchemy2 import Geography
from geoalchemy2.elements import WKTElement
from sqlalchemy import and_, cast, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .config import settings
from .db import get_db
from .models import DataSource, DataSyncLog, Incident, AgentRun, AgentExecutionLog, ApprovalRequest, PortalAction
from .schemas import DashboardSummary, DataSourceRead, DataSyncLogRead, DuplicateCandidate, IncidentCreate, IncidentList, IncidentRead, KnowledgeDocumentCreate, KnowledgeDocumentRead, KnowledgeSearchRequest, MLPredictionRead, RiskAssessment, TrendPoint, AgentRunRequest, ApprovalDecision, AgentRunRead, AgentLogRead, PortalActionRequest, PortalActionRead
from .ml import anomaly_summary, classify_incident, duplicate_candidates, evaluation_metrics, risk_assessment
from .impact import build_impact_network
from .knowledge import extract_upload, ingest_document, reindex_document, search_knowledge
from .vector_store import delete_document
from .models import KnowledgeDocument
from .agentic import start_investigation, decide_run
from .rpa import create_portal_action
from .analytics import summary as analytics_summary, csv_export, heatmap, pdf_report
from .errors import CivoraServiceError

router = APIRouter(prefix="/api/v1")


def _paginate_incidents(query, db: Session, page: int, page_size: int, ordering=None) -> IncidentList:
    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    ordering = ordering or (Incident.reported_at.desc(), Incident.id.desc())
    items = db.scalars(
        query.order_by(*ordering)
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    total_pages = (total + page_size - 1) // page_size if total else 0
    return IncidentList(items=items, total=total, page=page, page_size=page_size, total_pages=total_pages)

@router.post("/agents/runs", response_model=AgentRunRead, tags=["agentic-ai"])
def create_agent_run(payload: AgentRunRequest, db: Session = Depends(get_db)) -> AgentRun:
    try: return start_investigation(db, payload)
    except ValueError as error: raise HTTPException(status_code=404, detail=str(error)) from error

@router.get("/agents/runs/{run_id}", response_model=AgentRunRead, tags=["agentic-ai"])
def get_agent_run(run_id: str, db: Session = Depends(get_db)) -> AgentRun:
    run = db.get(AgentRun, run_id)
    if run is None: raise HTTPException(status_code=404, detail="Agent run not found")
    return run

@router.get("/agents/runs/{run_id}/logs", response_model=list[AgentLogRead], tags=["agentic-ai"])
def get_agent_logs(run_id: str, db: Session = Depends(get_db)) -> list[AgentExecutionLog]:
    return list(db.scalars(select(AgentExecutionLog).where(AgentExecutionLog.run_id == run_id).order_by(AgentExecutionLog.created_at)).all())

@router.post("/agents/runs/{run_id}/approval", response_model=AgentRunRead, tags=["agentic-ai"])
def approve_agent_run(run_id: str, payload: ApprovalDecision, db: Session = Depends(get_db)) -> AgentRun:
    try: return decide_run(db, run_id, payload.approved, payload.decided_by, payload.note)
    except ValueError as error: raise HTTPException(status_code=404, detail=str(error)) from error

@router.post("/rpa/portal-actions", response_model=PortalActionRead, tags=["rpa"])
def submit_portal_action(payload: PortalActionRequest, db: Session = Depends(get_db)) -> PortalAction:
    try: return create_portal_action(db, payload.incident_id, payload.action_type, payload.payload)
    except ValueError as error: raise HTTPException(status_code=404, detail=str(error)) from error

@router.get("/rpa/portal", response_class=HTMLResponse, include_in_schema=False)
def simulated_portal() -> str:
    return """<!doctype html><html><body><h1>Municipal Action Portal</h1><form method='post'><label>Incident ID<input aria-label='Incident ID' name='incident_id'></label><label>Action type<input aria-label='Action type' name='action_type' value='create-work-order'></label><button type='submit'>Submit action</button></form></body></html>"""

@router.post("/rpa/portal", response_class=HTMLResponse, include_in_schema=False)
def simulated_portal_submit(incident_id: str = Form(...), action_type: str = Form("create-work-order"), db: Session = Depends(get_db)) -> str:
    try: action = create_portal_action(db, incident_id, action_type, {})
    except ValueError as error: raise HTTPException(status_code=404, detail=str(error)) from error
    return f"<html><body><h1>Action submitted</h1><div data-portal-reference='{action.portal_reference}'>{action.portal_reference}</div></body></html>"

@router.get("/rpa/portal-actions", response_model=list[PortalActionRead], tags=["rpa"])
def list_portal_actions(db: Session = Depends(get_db)) -> list[PortalAction]:
    return list(db.scalars(select(PortalAction).order_by(PortalAction.created_at.desc()).limit(100)).all())

@router.get("/analytics/summary", tags=["analytics"])
def analytics_dashboard(city: str = "Meerut", db: Session = Depends(get_db)) -> dict: return analytics_summary(db, city)

@router.get("/analytics/heatmap", tags=["analytics"])
def analytics_heatmap(city: str = "Meerut", db: Session = Depends(get_db)) -> list[dict]: return heatmap(db, city)

@router.get("/analytics/incidents.csv", response_class=PlainTextResponse, tags=["analytics"])
def analytics_csv(city: str = "Meerut", db: Session = Depends(get_db)) -> str: return csv_export(db, city)

@router.get("/analytics/report.pdf", tags=["analytics"])
def analytics_pdf(city: str = "Meerut", db: Session = Depends(get_db)) -> Response: return Response(content=pdf_report(db, city), media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=nagar-pravah-{city.lower()}-report.pdf"})

@router.post("/knowledge/documents", response_model=KnowledgeDocumentRead, tags=["knowledge"])
def create_knowledge_document(payload: KnowledgeDocumentCreate, db: Session = Depends(get_db)) -> KnowledgeDocument:
    return ingest_document(db, payload.title, payload.organisation, payload.category, payload.content, payload.source_url, payload.verification_status)

@router.post("/knowledge/upload", response_model=KnowledgeDocumentRead, tags=["knowledge"])
def upload_knowledge_document(file: UploadFile = File(...), organisation: str = Form(...), category: str = Form(...), verification_status: str = Form("Unverified"), source_url: str | None = Form(None), db: Session = Depends(get_db)) -> KnowledgeDocument:
    if not file.filename: raise HTTPException(status_code=400, detail="A filename is required")
    payload = file.file.read()
    if len(payload) > 10 * 1024 * 1024: raise HTTPException(status_code=413, detail="Document exceeds the 10 MB limit")
    try: content, page_chunks = extract_upload(file.filename, payload)
    except (ValueError, UnicodeDecodeError) as error: raise HTTPException(status_code=400, detail=str(error)) from error
    if len(content.strip()) < 20: raise HTTPException(status_code=400, detail="Document contains insufficient readable text")
    return ingest_document(db, Path(file.filename).stem, organisation, category, content, source_url, verification_status, page_chunks)

@router.get("/knowledge/documents", response_model=list[KnowledgeDocumentRead], tags=["knowledge"])
def list_knowledge_documents(db: Session = Depends(get_db)) -> list[KnowledgeDocument]:
    return list(db.scalars(select(KnowledgeDocument).order_by(KnowledgeDocument.created_at.desc())).all())

@router.delete("/knowledge/documents/{document_id}", tags=["knowledge"])
def delete_knowledge_document(document_id: str, db: Session = Depends(get_db)) -> dict:
    document = db.scalar(select(KnowledgeDocument).where(KnowledgeDocument.id == document_id))
    if document is None: raise HTTPException(status_code=404, detail="Knowledge document not found")
    try: delete_document(document.id)
    except Exception: pass
    db.delete(document); db.commit()
    return {"status": "deleted", "document_id": document_id}

@router.post("/knowledge/documents/{document_id}/reindex", tags=["knowledge"])
def reindex_knowledge_document(document_id: str, db: Session = Depends(get_db)) -> dict:
    try: reindex_document(db, document_id)
    except ValueError as error: raise HTTPException(status_code=404, detail=str(error)) from error
    except Exception as error: raise CivoraServiceError("RAG_INDEXING_FAILED", "Knowledge indexing is temporarily unavailable") from error
    return {"status": "reindexed", "document_id": document_id, "retrieval_method": "qdrant-semantic"}

@router.post("/knowledge/search", tags=["knowledge"])
def search_knowledge_documents(payload: KnowledgeSearchRequest, db: Session = Depends(get_db)) -> list[dict]:
    try: return search_knowledge(db, payload.query, payload.limit)
    except Exception as error: raise CivoraServiceError("RAG_RETRIEVAL_FAILED", "Knowledge retrieval is temporarily unavailable") from error

@router.get("/impact-network", tags=["impact-network"])
def impact_network(city: str = "Meerut", db: Session = Depends(get_db)) -> dict:
    return build_impact_network(db, city=city)

@router.get("/impact-network/{incident_id}", tags=["impact-network"])
def incident_impact_network(incident_id: str, db: Session = Depends(get_db)) -> dict:
    if db.scalar(select(Incident).where(Incident.incident_id == incident_id)) is None: raise HTTPException(status_code=404, detail="Incident not found")
    return build_impact_network(db, incident_id=incident_id)

@router.get("/data-sources", response_model=list[DataSourceRead], tags=["data-sources"])
def list_data_sources(db: Session = Depends(get_db)) -> list[DataSource]:
    return list(db.scalars(select(DataSource).order_by(DataSource.name)).all())

@router.get("/data-sources/{source_key}/logs", response_model=list[DataSyncLogRead], tags=["data-sources"])
def data_source_logs(source_key: str, db: Session = Depends(get_db)) -> list[DataSyncLog]:
    source = db.scalar(select(DataSource).where(DataSource.key == source_key))
    if source is None: raise HTTPException(status_code=404, detail="Data source not found")
    return list(db.scalars(select(DataSyncLog).where(DataSyncLog.data_source_id == source.id).order_by(DataSyncLog.started_at.desc()).limit(20)).all())

@router.post("/data-sources/{source_key}/test", response_model=DataSyncLogRead, tags=["data-sources"])
def test_data_source(source_key: str, db: Session = Depends(get_db)) -> DataSyncLog:
    source = db.scalar(select(DataSource).where(DataSource.key == source_key))
    if source is None: raise HTTPException(status_code=404, detail="Data source not found")
    now = datetime.now(timezone.utc)
    if source.is_synthetic:
        status, message, records = "ok", "Local synthetic dataset is available.", source.record_count
    else:
        status, message, records = "unavailable", "Connector is not configured; no live availability is being claimed.", 0
    log = DataSyncLog(data_source_id=source.id, started_at=now, completed_at=now, status=status, records_seen=records, message=message)
    db.add(log); db.commit(); db.refresh(log)
    return log

@router.get("/incidents/locations", tags=["incidents"])
def incident_locations(db: Session = Depends(get_db)) -> dict:
    rows = db.execute(select(Incident.state, Incident.city).distinct().order_by(Incident.state, Incident.city)).all()
    return {"states": sorted({state for state, _ in rows}), "cities": [{"name": city, "state": state} for state, city in rows]}

@router.post("/incidents", response_model=IncidentRead, status_code=201, tags=["incidents"])
def create_incident(payload: IncidentCreate, db: Session = Depends(get_db)) -> Incident:
    values = payload.model_dump()
    values["location"] = WKTElement(f"POINT({payload.longitude} {payload.latitude})", srid=4326)
    incident = Incident(**values)
    db.add(incident)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=409, detail="An incident with this incident_id already exists") from error
    db.refresh(incident)
    return incident

@router.get("/incidents", response_model=IncidentList, tags=["incidents"])
def list_incidents(page: int = Query(1, ge=1), page_size: int = Query(settings.default_page_size, ge=1, le=settings.max_page_size), search: str | None = None, state: str | None = None, city: str | None = None, incident_type: str | None = None, severity: str | None = None, status: str | None = None, db: Session = Depends(get_db)) -> IncidentList:
    query = select(Incident)
    if state: query = query.where(Incident.state == state)
    if city: query = query.where(Incident.city == city)
    if search:
        term = f"%{search.strip()}%"
        query = query.where(
            (Incident.incident_id.ilike(term))
            | (Incident.title.ilike(term))
            | (Incident.description.ilike(term))
            | (Incident.incident_type.ilike(term))
            | (Incident.locality.ilike(term))
            | (Incident.city.ilike(term))
            | (Incident.district.ilike(term))
        )
    if incident_type: query = query.where(Incident.incident_type == incident_type)
    if severity: query = query.where(Incident.severity == severity)
    if status: query = query.where(Incident.status == status)
    return _paginate_incidents(query, db, page, page_size)

@router.get("/incidents/{incident_id}", response_model=IncidentRead, tags=["incidents"])
def get_incident(incident_id: str, db: Session = Depends(get_db)) -> Incident:
    incident = db.scalar(select(Incident).where(Incident.incident_id == incident_id))
    if incident is None: raise HTTPException(status_code=404, detail="Incident not found")
    return incident

@router.post("/incidents/{incident_id}/classify", response_model=MLPredictionRead, tags=["machine-learning"])
def classify_incident_route(incident_id: str, db: Session = Depends(get_db)) -> MLPredictionRead:
    incident = db.scalar(select(Incident).where(Incident.incident_id == incident_id))
    if incident is None: raise HTTPException(status_code=404, detail="Incident not found")
    try: return classify_incident(db, incident)
    except Exception as error: raise CivoraServiceError("ML_PREDICTION_FAILED", "Incident classification is temporarily unavailable") from error

@router.post("/incidents/{incident_id}/detect-duplicates", response_model=list[DuplicateCandidate], tags=["machine-learning"])
def detect_duplicates(incident_id: str, db: Session = Depends(get_db)) -> list[dict]:
    incident = db.scalar(select(Incident).where(Incident.incident_id == incident_id))
    if incident is None: raise HTTPException(status_code=404, detail="Incident not found")
    try: return duplicate_candidates(db, incident)
    except Exception as error: raise CivoraServiceError("ML_DUPLICATE_DETECTION_FAILED", "Duplicate detection is temporarily unavailable") from error

@router.get("/incidents/{incident_id}/risk", response_model=RiskAssessment, tags=["machine-learning"])
def assess_incident_risk(incident_id: str, db: Session = Depends(get_db)) -> dict:
    incident = db.scalar(select(Incident).where(Incident.incident_id == incident_id))
    if incident is None: raise HTTPException(status_code=404, detail="Incident not found")
    locality_count = db.scalar(select(func.count()).select_from(Incident).where(Incident.city == incident.city, Incident.locality == incident.locality)) or 0
    return risk_assessment(incident, locality_count)

@router.get("/analytics/anomalies", tags=["machine-learning"])
def incident_anomalies(city: str = "Meerut", db: Session = Depends(get_db)) -> list[dict]:
    try: return anomaly_summary(db, city)
    except Exception as error: raise CivoraServiceError("ML_ANOMALY_FAILED", "Incident anomaly analysis is temporarily unavailable") from error

@router.get("/ml/evaluation", tags=["machine-learning"])
def ml_evaluation(db: Session = Depends(get_db)) -> dict:
    try: return evaluation_metrics(db)
    except Exception as error: raise CivoraServiceError("ML_EVALUATION_FAILED", "Model evaluation is temporarily unavailable") from error

@router.get("/maps/incidents", response_model=IncidentList, tags=["maps"])
def map_incidents(page: int = Query(1, ge=1), page_size: int = Query(settings.default_page_size, ge=1, le=settings.max_page_size), state: str | None = None, city: str | None = None, search: str | None = None, severity: str | None = None, incident_type: str | None = None, status: str | None = None, latitude: float | None = Query(None, ge=-90, le=90), longitude: float | None = Query(None, ge=-180, le=180), radius_km: float = Query(25, gt=0, le=100), db: Session = Depends(get_db)) -> IncidentList:
    query = select(Incident)
    if state: query = query.where(Incident.state == state)
    if city: query = query.where(Incident.city == city)
    if search:
        term = f"%{search.strip()}%"
        query = query.where((Incident.incident_id.ilike(term)) | (Incident.title.ilike(term)) | (Incident.description.ilike(term)) | (Incident.incident_type.ilike(term)) | (Incident.locality.ilike(term)) | (Incident.city.ilike(term)) | (Incident.district.ilike(term)))
    if severity: query = query.where(Incident.severity == severity)
    if incident_type: query = query.where(Incident.incident_type == incident_type)
    if status: query = query.where(Incident.status == status)
    if (latitude is None) != (longitude is None):
        raise HTTPException(status_code=422, detail="latitude and longitude must be provided together")
    if latitude is not None and longitude is not None:
        point = cast(func.ST_SetSRID(func.ST_MakePoint(longitude, latitude), 4326), Geography(geometry_type="POINT", srid=4326))
        query = query.where(func.ST_DWithin(Incident.location, point, radius_km * 1000))
        return _paginate_incidents(query, db, page, page_size, (func.ST_Distance(Incident.location, point), Incident.reported_at.desc(), Incident.id.desc()))
    return _paginate_incidents(query, db, page, page_size)

@router.get("/dashboard/summary", response_model=DashboardSummary, tags=["dashboard"])
def dashboard_summary(city: str = "Meerut", db: Session = Depends(get_db)) -> DashboardSummary:
    active = Incident.status.not_in(("Resolved", "Rejected"))
    critical = and_(active, Incident.severity == "Critical")
    high_risk = and_(active, Incident.severity.in_(("Critical", "High")))
    pending = and_(active, Incident.status.in_(("New", "AI Analysed", "Awaiting Approval")))
    stats = db.execute(select(
        func.count(Incident.id).label("total"),
        func.count(Incident.id).filter(active).label("active"),
        func.count(Incident.id).filter(critical).label("critical"),
        func.count(func.distinct(Incident.locality)).filter(active).label("locations"),
        func.count(func.distinct(Incident.locality)).filter(high_risk).label("risk_zones"),
        func.count(Incident.id).filter(pending).label("pending"),
        func.bool_and(Incident.is_synthetic).label("synthetic"),
    ).where(Incident.city == city)).one()
    return DashboardSummary(city=city, active_incidents=stats.active, critical_incidents=stats.critical, affected_locations=stats.locations, high_risk_zones=stats.risk_zones, pending_actions=stats.pending, synthetic_data=bool(stats.synthetic) if stats.total else True)

@router.get("/dashboard/trends", response_model=list[TrendPoint], tags=["dashboard"])
def dashboard_trends(city: str = "Meerut", days: int = Query(7, ge=1, le=31), db: Session = Depends(get_db)) -> list[TrendPoint]:
    start = datetime.now(timezone.utc) - timedelta(days=days - 1)
    counts = {(start + timedelta(days=i)).date().isoformat(): 0 for i in range(days)}
    rows = db.execute(select(func.date(Incident.reported_at).label("date"), func.count(Incident.id).label("count")).where(Incident.city == city, Incident.reported_at >= start).group_by(func.date(Incident.reported_at))).all()
    for row in rows:
        if str(row.date) in counts: counts[str(row.date)] = row.count
    return [TrendPoint(date=key, count=value) for key, value in counts.items()]
