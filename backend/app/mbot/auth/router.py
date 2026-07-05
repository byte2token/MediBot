from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from app.mbot.auth.deps import get_current_user
from app.mbot.auth.jwt import create_token
from app.mbot.auth.users import verify_user

router = APIRouter()


# ---------------------------------------------------------------------------
# Request / response models
# ---------------------------------------------------------------------------

class LoginRequest(BaseModel):
    username: str
    password: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"username": "doctor", "password": "doctor123"},
            ]
        }
    }


class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    role: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "access_token": "<jwt>",
                    "token_type": "bearer",
                    "role": "doctor",
                }
            ]
        }
    }


class MeResponse(BaseModel):
    username: str
    role: str

    model_config = {
        "json_schema_extra": {
            "examples": [{"username": "doctor", "role": "doctor"}]
        }
    }


class ErrorResponse(BaseModel):
    detail: str


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@router.post(
    "/login",
    response_model=LoginResponse,
    summary="Obtain a Bearer JWT",
    description=(
        "Authenticate with username and password. "
        "Returns a signed JWT valid for `ACCESS_TOKEN_EXPIRE_MINUTES` minutes (default 8 h). "
        "Use the token as `Authorization: Bearer <token>` on all protected endpoints, "
        "or click the **Authorize** button at the top of the Swagger UI."
    ),
    responses={
        401: {"model": ErrorResponse, "description": "Invalid credentials"},
    },
    tags=["auth"],
)
def login(req: LoginRequest):
    user = verify_user(req.username, req.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )
    token = create_token(user["username"], user["role"])
    return LoginResponse(access_token=token, token_type="bearer", role=user["role"])


@router.get(
    "/me",
    response_model=MeResponse,
    summary="Current user identity",
    description="Returns the username and role encoded in the Bearer token.",
    responses={
        401: {"model": ErrorResponse, "description": "Missing or invalid token"},
    },
    tags=["auth"],
)
def me(current_user=Depends(get_current_user)):
    return MeResponse(username=current_user["sub"], role=current_user["role"])
