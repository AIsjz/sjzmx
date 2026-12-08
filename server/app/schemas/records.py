from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class RecordCreate(BaseModel):
    title: str
    mode_name: str
    operator_name: Optional[str] = None
    description: Optional[str] = None
    images: List[str] = []


class RecordResponse(BaseModel):
    id: int
    username: str
    avatar: Optional[str]
    create_time: datetime
    mode_name: Optional[str]
    status: int
    title: str
    description: Optional[str]
    images: List[str]
    likes_count: int
    comments_count: int
    is_liked: bool
    is_collected: bool
    is_mine: bool


class UserProfileResponse(BaseModel):
    id: int
    username: str
    nickname: str
    avatar: Optional[str]
    bio: Optional[str]
    role: int
    publish_count: int
    like_count: int
    collect_count: int

# 🌟 修改：发布评论时带 parent_id


class CommentCreate(BaseModel):
    content: str
    parent_id: Optional[int] = None
    reply_to_user_id: Optional[int] = None

# 🌟 修改：返回评论时带上楼中楼信息


class CommentResponse(BaseModel):
    id: int
    username: str
    avatar: Optional[str]
    content: str
    create_time: datetime
    is_mine: bool
    parent_id: Optional[int] = None
    reply_to_name: Optional[str] = None  # 被回复人的昵称


class CategoryCreate(BaseModel):
    name: str
    sort_order: int = 0


class CategoryResponse(BaseModel):
    id: int
    name: str
    sort_order: int
