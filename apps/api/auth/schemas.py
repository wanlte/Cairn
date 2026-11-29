from typing import Literal

from pydantic import BaseModel, EmailStr, Field

AvatarPreset = Literal["spark", "star", "heart", "zap", "sun", "pulse"]
AvatarColor = Literal["#4F46E5", "#14B8A6", "#0F766E", "#B45309", "#B42318", "#6D5DF6"]


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: int
    email: EmailStr


class UserProfileResponse(BaseModel):
    id: int
    email: EmailStr
    nickname: str
    bio: str
    avatar_preset: AvatarPreset
    avatar_color: AvatarColor


class UpdateProfileRequest(BaseModel):
    nickname: str = Field(default="", max_length=30)
    bio: str = Field(default="", max_length=160)
    avatar_preset: AvatarPreset = "spark"
    avatar_color: AvatarColor = "#4F46E5"


class ChangePasswordRequest(BaseModel):
    old_password: str = Field(min_length=8, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)
