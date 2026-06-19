from pydantic import BaseModel, EmailStr


class ScanResultResponse(BaseModel):
    id: str
    fileName: str
    fileType: str
    mimeType: str
    realProbability: float
    aiProbability: float
    confidence: float
    category: str
    explanation: str
    riskLevel: str
    createdAt: str
    details: dict


class ScanHistoryItem(BaseModel):
    id: str
    fileName: str
    fileType: str
    realProbability: float
    aiProbability: float
    riskLevel: str
    createdAt: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    plan: str
    scansUsed: int
    scansLimit: int


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class AdminStatsResponse(BaseModel):
    totalUsers: int
    totalScans: int
    scansToday: int
    modelAccuracy: float
    activeUsers: int
    systemHealth: str
