from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
from typing import Optional

class Notification(SQLModel, table=True):
    __tablename__ = "notification"  # type: ignore
    id: int | None = Field(default=None, primary_key=True)
    # 接收者
    user_id: int = Field(foreign_key="user.id", nullable=False, index=True)
    # 发送者（如果是系统审核消息，可以为空）
    sender_id: Optional[int] = Field(default=None, foreign_key="user.id")
    # 消息类型：like, comment, audit
    type: str = Field(max_length=20, nullable=False)
    # 消息文本
    content: str = Field(max_length=255, nullable=False)
    # 关联的战绩ID，点击消息可以跳转
    record_id: Optional[int] = Field(default=None, nullable=True)
    # 是否已读
    is_read: bool = Field(default=False, nullable=False)
    create_time: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)