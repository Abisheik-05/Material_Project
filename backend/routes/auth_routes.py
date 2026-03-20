from fastapi import APIRouter
from backend.models.user_model import UserRegister, UserLogin
from backend.services.auth_service import register_user, authenticate_user

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

@router.post("/register")
def register(user: UserRegister):
    return register_user(user)

@router.post("/login")
def login(user: UserLogin):
    return authenticate_user(user)
