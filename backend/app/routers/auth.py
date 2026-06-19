from fastapi import APIRouter

from app.schemas import TokenResponse, UserResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login():
    return TokenResponse(access_token="demo-token-truthscan-ai")


@router.get("/me", response_model=UserResponse)
def get_current_user():
    return UserResponse(
        id=1,
        name="Alex Morgan",
        email="alex.morgan@company.com",
        plan="professional",
        scansUsed=342,
        scansLimit=500,
    )
