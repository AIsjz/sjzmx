from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
from sqlalchemy import UniqueConstraint
from typing import Optional


class Record(SQLModel, table=True):
    __tablename__ = "record"  # type: ignore
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", nullable=False, index=True)
    title: str = Field(max_length=50, nullable=False)
    description: str | None = Field(default=None, max_length=1000)
    map_name: str | None = Field(default=None, max_length=20)
    operator_name: str | None = Field(default=None, max_length=20)
    status: int = Field(default=0, nullable=False)
    like_count: int = Field(default=0, nullable=False)
    comment_count: int = Field(default=0, nullable=False)
    create_time: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    update_time: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc), nullable=False)


class RecordImage(SQLModel, table=True):
    __tablename__ = "record_image"  # type: ignore
    id: int | None = Field(default=None, primary_key=True)
    record_id: int = Field(foreign_key="record.id", nullable=False, index=True)
    image_url: str = Field(max_length=255, nullable=False)
    sort_order: int = Field(default=0, nullable=False)
    create_time: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc), nullable=False)


class RecordLike(SQLModel, table=True):
    __tablename__ = "record_like"  # type: ignore
    id: int | None = Field(default=None, primary_key=True)
    record_id: int = Field(foreign_key="record.id", nullable=False)
    user_id: int = Field(foreign_key="user.id", nullable=False)
    create_time: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    __table_args__ = (UniqueConstraint(
        "record_id", "user_id", name="uq_record_user"),)


class MapCategory(SQLModel, table=True):
    __tablename__ = "map_category"  # type: ignore
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(max_length=50, nullable=False, unique=True)
    sort_order: int = Field(default=0, nullable=False)
    create_time: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc), nullable=False)


class RecordCollect(SQLModel, table=True):
    __tablename__ = "record_collect"  # type: ignore
    id: int | None = Field(default=None, primary_key=True)
    record_id: int = Field(foreign_key="record.id", nullable=False)
    user_id: int = Field(foreign_key="user.id", nullable=False)
    create_time: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    __table_args__ = (UniqueConstraint(
        "record_id", "user_id", name="uq_collect_record_user"),)

# 🌟 修改：评论表新增 parent_id 和 reply_to_user_id


class Comment(SQLModel, table=True):
    __tablename__ = "comment"  # type: ignore
    id: int | None = Field(default=None, primary_key=True)
    record_id: int = Field(foreign_key="record.id", nullable=False, index=True)
    user_id: int = Field(foreign_key="user.id", nullable=False)
    content: str = Field(max_length=500, nullable=False)

    parent_id: Optional[int] = Field(default=None, nullable=True)  # 父评论ID
    reply_to_user_id: Optional[int] = Field(
        default=None, nullable=True)  # 回复给谁

    create_time: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc), nullable=False)
