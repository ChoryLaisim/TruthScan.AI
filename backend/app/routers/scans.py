import os
import uuid
from datetime import datetime

import aiofiles
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.config import settings
from app.database import FileCategory, RiskLevel, Scan, get_db
from app.schemas import ScanHistoryItem, ScanResultResponse
from app.services.analysis import analyze_file, deserialize_details, serialize_details

router = APIRouter(prefix="/scans", tags=["scans"])

ALLOWED_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "video/mp4",
    "video/quicktime",
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "audio/mpeg",
    "audio/wav",
}


@router.post("/analyze", response_model=ScanResultResponse)
async def analyze_upload(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Unsupported file type")

    content = await file.read()
    max_bytes = settings.max_file_size_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(status_code=400, detail="File too large")

    os.makedirs(settings.upload_dir, exist_ok=True)
    ext = os.path.splitext(file.filename or "upload")[1]
    stored_name = f"{uuid.uuid4().hex}{ext}"
    path = os.path.join(settings.upload_dir, stored_name)

    async with aiofiles.open(path, "wb") as f:
        await f.write(content)

    result = analyze_file(file.filename or stored_name, file.content_type or "application/octet-stream")

    scan = Scan(
        id=result["id"],
        file_name=result["fileName"],
        file_type=FileCategory(result["fileType"]),
        mime_type=result["mimeType"],
        real_probability=result["realProbability"],
        ai_probability=result["aiProbability"],
        confidence=result["confidence"],
        category=result["category"],
        explanation=result["explanation"],
        risk_level=RiskLevel(result["riskLevel"]),
        details=serialize_details(result["details"]),
    )
    db.add(scan)
    db.commit()

    return ScanResultResponse(**result)


@router.get("/history", response_model=list[ScanHistoryItem])
def get_scan_history(limit: int = 20, db: Session = Depends(get_db)):
    scans = db.query(Scan).order_by(Scan.created_at.desc()).limit(limit).all()
    return [
        ScanHistoryItem(
            id=s.id,
            fileName=s.file_name,
            fileType=s.file_type.value,
            realProbability=s.real_probability,
            aiProbability=s.ai_probability,
            riskLevel=s.risk_level.value,
            createdAt=s.created_at.isoformat() if s.created_at else datetime.utcnow().isoformat(),
        )
        for s in scans
    ]


@router.get("/{scan_id}", response_model=ScanResultResponse)
def get_scan(scan_id: str, db: Session = Depends(get_db)):
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")

    return ScanResultResponse(
        id=scan.id,
        fileName=scan.file_name,
        fileType=scan.file_type.value,
        mimeType=scan.mime_type or "",
        realProbability=scan.real_probability,
        aiProbability=scan.ai_probability,
        confidence=scan.confidence,
        category=scan.category or "",
        explanation=scan.explanation or "",
        riskLevel=scan.risk_level.value,
        createdAt=scan.created_at.isoformat() if scan.created_at else "",
        details=deserialize_details(scan.details),
    )
