"""
Pydantic schemas for authentication endpoints.
"""

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    """POST /auth/register body."""
    email: EmailStr
    password: str = Field(min_length=8, description="Minimum 8 characters")
    name: str | None = None


class LoginRequest(BaseModel):
    """POST /auth/login body."""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """Public user information returned to the client."""
    id: str
    email: str
    name: str | None = None

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    """JWT token response after login/register."""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
