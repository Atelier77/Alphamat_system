from pydantic import BaseModel, Field, field_validator, ConfigDict, EmailStr
from uuid import UUID
from datetime import datetime


class RegisterRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    username: str = Field(..., pattern=r"^[a-z0-9_]{3,32}$")
    email: EmailStr
    display_name: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=12, max_length=128)
    birth_date: datetime | None = None

    @field_validator("display_name")
    @classmethod
    def validate_display_name(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Name cannot be only whitespaces")
        return v.strip()


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    username: str
    password: str


class VerifyCodeRequest(BaseModel):
    email: EmailStr
    code: str = Field(..., pattern=r"^\d{6}$")


class RecoveryRequest(BaseModel):
    email: EmailStr


class RecoveryResponse(BaseModel):
    users: list[str]


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    username: str
    email: str
    display_name: str
    role: str
    is_verified: bool
    created_at: datetime
    