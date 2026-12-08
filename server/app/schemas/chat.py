# AI 客服相关请求/响应模型

from pydantic import BaseModel, Field
from typing import Optional, List, Literal


class ChatMessage(BaseModel):
    """一条对话消息 —— 与 OpenAI messages 结构保持一致"""
    role: Literal["user", "assistant"] = "user"  # 客服场景只允许这两种角色
    content: str = Field(default="", max_length=4000)


class ChatRequest(BaseModel):
    """客服对话请求：当前提问 + 前端维护的历史消息（用于多轮上下文）"""
    message: str = Field(default="", max_length=2000, description="用户本轮提问")
    history: Optional[List[ChatMessage]] = Field(
        default_factory=list,
        description="历史消息，前端按 [{role, content}] 顺序传入，后端只取最近若干条",
    )


class ChatReplyData(BaseModel):
    """客服对话响应的 data 部分"""
    success: bool = True                 # 是否成功拿到 AI 回复
    reply: str = ""                      # 展示给用户的文本（失败时为友好提示文案）
    error_code: Optional[str] = None     # 失败时的业务错误码，便于前端区分提示样式
    model: Optional[str] = None          # 实际使用的模型名
    create_time: Optional[str] = None    # 回复时间字符串
