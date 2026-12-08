from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
from typing import Optional


class User(SQLModel, table=True):
    __tablename__ = "user"  # type: ignore
    id: int | None = Field(default=None, primary_key=True)
    username: str = Field(max_length=20, unique=True, nullable=False)
    password_hash: str = Field(max_length=128, nullable=False)
    nickname: str = Field(max_length=30, nullable=False)
    avatar: str | None = Field(default=None, max_length=255)
    bio: str | None = Field(default=None, max_length=120)
    role: int = Field(default=0, nullable=False)
    status: int = Field(default=1, nullable=False)
    ban_until: Optional[datetime] = Field(default=None, nullable=True)

    # 🌟 新增：单设备登录用的 Token
    current_token: Optional[str] = Field(
        default=None, max_length=255, nullable=True)

    create_time: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    update_time: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        nullable=False
    )
