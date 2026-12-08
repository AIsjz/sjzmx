from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class RegisterSchema(BaseModel):
    username: str
    password: str
    nickname: str


class LoginSchema(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    nickname: str
    avatar: Optional[str] = None
    bio: Optional[str] = None


class AdminUserResponse(BaseModel):
    id: int
    username: str
    nickname: str
    avatar: Optional[str] = None
    role: int
    status: int
    ban_until: Optional[datetime] = None
    create_time: datetime


class UpdateProfileSchema(BaseModel):
    nickname: Optional[str] = None
    bio: Optional[str] = None
    avatar: Optional[str] = None


class UpdatePasswordSchema(BaseModel):
    old_password: str
    new_password: str
