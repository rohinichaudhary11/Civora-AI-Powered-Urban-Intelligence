from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from .auth import get_current_user, role_name
from .config import settings
from .db import get_db
from .models import Complaint, ComplaintAttachment, User
from .schemas import ComplaintRead, ComplaintStatusUpdate

router = APIRouter(prefix="/api/v1/complaints", tags=["citizen-complaints"])
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_FILE_BYTES = 5 * 1024 * 1024

def read_complaint(item: Complaint) -> dict:
    return {"id": item.id, "complaint_number": item.complaint_number, "category": item.category, "description": item.description, "latitude": item.latitude, "longitude": item.longitude, "status": item.status, "created_at": item.created_at, "updated_at": item.updated_at}

def can_administer(db: Session, user: User) -> bool:
    return role_name(db, user) in {"Super Admin", "Municipal Admin", "Ward Officer"}

@router.post("", response_model=ComplaintRead, status_code=201)
async def submit_complaint(category: str = Form(...), description: str = Form(...), latitude: float | None = Form(default=None), longitude: float | None = Form(default=None), photograph: UploadFile | None = File(default=None), user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    if role_name(db, user) != "Citizen": raise HTTPException(status_code=403, detail="Only Citizen accounts can submit citizen complaints")
    if not category.strip() or len(description.strip()) < 10: raise HTTPException(status_code=422, detail="Category and a meaningful description are required")
    complaint = Complaint(complaint_number=f"NP-C-{uuid4().hex[:10].upper()}", citizen_id=user.id, category=category.strip(), description=description.strip(), latitude=latitude, longitude=longitude)
    db.add(complaint); db.flush()
    if photograph:
        if photograph.content_type not in ALLOWED_TYPES: raise HTTPException(status_code=415, detail="Only JPEG, PNG and WebP photographs are accepted")
        content = await photograph.read(MAX_FILE_BYTES + 1)
        if len(content) > MAX_FILE_BYTES: raise HTTPException(status_code=413, detail="Photograph must be 5 MB or smaller")
        folder = Path(settings.upload_dir) / "complaints"; folder.mkdir(parents=True, exist_ok=True); stored = folder / f"{complaint.id}-{uuid4().hex}{Path(photograph.filename or 'upload').suffix.lower()}"; stored.write_bytes(content)
        db.add(ComplaintAttachment(complaint_id=complaint.id, original_name=photograph.filename or "photograph", stored_path=str(stored), content_type=photograph.content_type, size_bytes=len(content)))
    db.commit(); db.refresh(complaint)
    return read_complaint(complaint)

@router.get("", response_model=list[ComplaintRead])
def list_complaints(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> list[dict]:
    query = select(Complaint).order_by(Complaint.created_at.desc())
    if role_name(db, user) == "Citizen": query = query.where(Complaint.citizen_id == user.id)
    elif not can_administer(db, user): raise HTTPException(status_code=403, detail="Insufficient permissions")
    return [read_complaint(item) for item in db.scalars(query.limit(100)).all()]

@router.get("/{complaint_id}", response_model=ComplaintRead)
def get_complaint(complaint_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    item = db.get(Complaint, complaint_id)
    if item is None: raise HTTPException(status_code=404, detail="Complaint not found")
    if role_name(db, user) == "Citizen" and item.citizen_id != user.id: raise HTTPException(status_code=404, detail="Complaint not found")
    if role_name(db, user) != "Citizen" and not can_administer(db, user): raise HTTPException(status_code=403, detail="Insufficient permissions")
    return read_complaint(item)

@router.patch("/{complaint_id}/status", response_model=ComplaintRead)
def update_complaint(complaint_id: str, payload: ComplaintStatusUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    if not can_administer(db, user): raise HTTPException(status_code=403, detail="Insufficient permissions")
    item = db.get(Complaint, complaint_id)
    if item is None: raise HTTPException(status_code=404, detail="Complaint not found")
    item.status = payload.status; item.internal_remarks = payload.internal_remarks; db.commit(); db.refresh(item)
    return read_complaint(item)
