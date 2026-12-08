from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class NotificationResponse(BaseModel):
    id: Optional[int] = None  # 🌟 核心修复：允许为 None，匹配 SQLModel
    sender_name: str
    sender_avatar: Optional[str] = None
    type: str
    content: str
    record_id: Optional[int] = None
    is_read: bool
    create_time: datetime
