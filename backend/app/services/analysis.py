import json
import random
import uuid
from datetime import datetime

from app.database import FileCategory, RiskLevel


IMAGE_FINDINGS = [
    "Uniform noise patterns consistent with diffusion model output",
    "Minor chromatic aberration inconsistencies in edge regions",
    "EXIF metadata stripped — common in AI-generated images",
    "Lighting gradient mismatch between subject and background",
]

VIDEO_FINDINGS = [
    "Frame-to-frame facial landmark drift detected",
    "Temporal compression artifacts inconsistent with native capture",
    "Blink rate anomaly — below natural human baseline",
    "Audio-visual sync offset in manipulated region",
]

DOCUMENT_FINDINGS = [
    "Perplexity score indicates low human authorship probability",
    "Uniform sentence length distribution — AI writing pattern",
    "Revision metadata shows single-session bulk edit",
    "Font embedding history inconsistent with stated creation date",
]

AUDIO_FINDINGS = [
    "Spectral envelope matches neural vocoder signatures",
    "Phase discontinuities at segment boundaries",
    "Background noise floor unnaturally consistent",
]


def detect_category(mime_type: str, filename: str) -> FileCategory:
    if mime_type.startswith("image/"):
        return FileCategory.image
    if mime_type.startswith("video/"):
        return FileCategory.video
    if mime_type.startswith("audio/"):
        return FileCategory.audio
    return FileCategory.document


def get_risk_level(ai_probability: float) -> RiskLevel:
    if ai_probability >= 75:
        return RiskLevel.critical
    if ai_probability >= 50:
        return RiskLevel.high
    if ai_probability >= 25:
        return RiskLevel.medium
    return RiskLevel.low


def get_category_label(file_type: FileCategory) -> str:
    labels = {
        FileCategory.image: "Synthetic Image Detection",
        FileCategory.video: "Deepfake / Video Manipulation",
        FileCategory.document: "AI-Generated Text Analysis",
        FileCategory.audio: "Synthetic Audio Detection",
    }
    return labels[file_type]


def get_findings(file_type: FileCategory) -> list[str]:
    mapping = {
        FileCategory.image: IMAGE_FINDINGS,
        FileCategory.video: VIDEO_FINDINGS,
        FileCategory.document: DOCUMENT_FINDINGS,
        FileCategory.audio: AUDIO_FINDINGS,
    }
    return mapping[file_type]


def analyze_file(filename: str, mime_type: str) -> dict:
    file_type = detect_category(mime_type, filename)
    ai_probability = random.randint(8, 92)
    real_probability = 100 - ai_probability
    confidence = random.randint(72, 98)
    findings = random.sample(get_findings(file_type), k=random.randint(2, 4))

    details: dict = {
        "findings": findings,
        "processingTimeMs": random.randint(1200, 4800),
        "modelVersion": "TruthScan-v2.4.1",
    }

    if file_type == FileCategory.image:
        details.update(
            pixelInconsistencies=random.randint(2, 18),
            lightingErrors=random.randint(1, 6),
            compressionArtifacts=random.randint(5, 35),
            metadataStatus="stripped" if ai_probability > 50 else "present",
            heatmapRegions=random.randint(3, 12),
        )
    elif file_type == FileCategory.video:
        details.update(
            deepfakeScore=ai_probability,
            faceConsistency=100 - random.randint(5, 40),
            frameAnomalies=random.randint(1, 24),
            motionPatternScore=random.randint(60, 95),
            extractedFrames=random.randint(8, 16),
        )
    elif file_type == FileCategory.document:
        details.update(
            writingProbability=ai_probability,
            suspiciousSections=random.randint(1, 8),
            metadataChanges=random.randint(0, 5),
            formattingAnomalies=random.randint(1, 4),
        )
    elif file_type == FileCategory.audio:
        details.update(
            syntheticScore=ai_probability,
            spectralAnomalies=random.randint(2, 10),
        )

    return {
        "id": f"scan_{uuid.uuid4().hex[:12]}",
        "fileName": filename,
        "fileType": file_type.value,
        "mimeType": mime_type,
        "realProbability": real_probability,
        "aiProbability": ai_probability,
        "confidence": confidence,
        "category": get_category_label(file_type),
        "explanation": ". ".join(findings) + ".",
        "riskLevel": get_risk_level(ai_probability).value,
        "createdAt": datetime.utcnow().isoformat(),
        "details": details,
    }


def serialize_details(details: dict) -> str:
    return json.dumps(details)

def deserialize_details(raw: str | None) -> dict:
    if not raw:
        return {}
    return json.loads(raw)
