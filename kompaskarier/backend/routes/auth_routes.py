from fastapi import APIRouter, Depends

from controllers import auth_controller as ctl
from controllers.auth_controller import public_user
from models.schemas import LoginIn, RegisterIn
from services.auth_service import current_user

router = APIRouter(prefix="/api/auth", tags=["Auth (UC01)"])


@router.post("/register")
def register(body: RegisterIn):
    return ctl.register(body)


@router.post("/login")
def login(body: LoginIn):
    return ctl.login(body)


@router.get("/me")
def me(user: dict = Depends(current_user)):
    return public_user(user)
