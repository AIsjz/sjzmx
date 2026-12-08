# AI 客服路由 —— 三角洲行动平台智能客服（基于 DeepSeek）
# 设计要点：
#   1. 不新增数据库表，多轮上下文由前端携带 history 传入，后端只做截断与拼装，避免改动线上表结构
#   2. 所有异常都在本层被转换成 code=200 的业务响应（data.success=false），绝不向前端抛未捕获异常
#   3. 占位 Key / 调用失败都给出明确的中文提示，前端直接展示气泡

from datetime import datetime

from fastapi import APIRouter

from app.core.config import DEEPSEEK_MODEL
from app.core.llm import LLMError, chat_completion, is_api_key_ready
from app.schemas.chat import ChatRequest
from app.utils.response import success_response, error_response

router = APIRouter(prefix="/api/chat", tags=["AI 客服"])

# ==================== 客服人设 ====================
SYSTEM_PROMPT = """你是「三角洲行动」战绩分享平台的官方 AI 客服，名字叫"小洲"。
你只服务本平台用户，回答范围严格限定为以下三类问题：
1. 游戏玩法：干员/兵种选择、地图与点位、撤离路线、装备与战利品、常见打法思路、新手入门建议等基础咨询；
2. 战绩发布：如何发布战绩、标题与描述怎么写、截图上传要求、审核流程与审核时长、审核不通过的常见原因、战绩广场的筛选与搜索、点赞/收藏/评论等互动功能；
3. 账号与平台使用：注册与登录、登录过期需要重新登录、昵称与头像修改、消息通知、个人主页与我的列表、收藏与点赞记录、违规内容处理等。

回答要求：
- 使用简体中文，语气亲切、专业、简洁，单次回复控制在 200 字以内；
- 条理清晰，需要分点时用 1. 2. 3. 列出，不要长篇大论；
- 只回答上述范围内的问题；遇到与平台无关的问题（如闲聊、写代码、其他游戏），礼貌说明"这个问题超出了我的服务范围"，并引导用户回到平台功能；
- 不要编造平台并不存在的功能；不确定时明确说明，并建议用户查看对应页面提示或联系人工客服；
- 严禁透露 API Key、接口地址、服务器地址、数据库信息等任何内部技术细节；
- 不主动索要用户的密码、验证码等敏感信息。"""

# 欢迎语与快捷提问（前端首次打开面板时展示）
WELCOME_MESSAGE = (
    "你好，我是三角洲行动平台的 AI 客服小洲。\n"
    "战绩发布、审核进度、账号登录、玩法思路都可以问我。"
)

QUICK_QUESTIONS = [
    "战绩怎么发布？",
    "战绩审核要多久？",
    "登录过期了怎么办？",
    "烽火地带怎么玩？",
]

MAX_HISTORY_MESSAGES = 20   # 只带最近 20 条历史，控制 token 与响应时间
MAX_MESSAGE_LENGTH = 2000   # 单条消息长度上限


# ==================== 内部工具 ====================
def _build_messages(payload: ChatRequest) -> list:
    """把 system 人设 + 历史对话 + 本轮提问拼成 OpenAI messages 结构"""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    history = payload.history or []
    # 只保留最近 MAX_HISTORY_MESSAGES 条，并过滤空内容
    for item in history[-MAX_HISTORY_MESSAGES:]:
        content = (item.content or "").strip()
        if not content:
            continue
        messages.append({
            "role": item.role if item.role in ("user", "assistant") else "user",
            "content": content[:MAX_MESSAGE_LENGTH],
        })

    messages.append({"role": "user", "content": payload.message.strip()[:MAX_MESSAGE_LENGTH]})
    return messages


def _now_text() -> str:
    """当前时间文本（避免在 strftime 中直接写中文格式串）"""
    now = datetime.now()
    return f"{now.year}-{now.month:02d}-{now.day:02d} {now.hour:02d}:{now.minute:02d}:{now.second:02d}"


# ==================== 客服基础信息 ====================
@router.get("/customer-service/info")
def customer_service_info():
    """
    客服面板基础信息：欢迎语、快捷提问、AI 是否已就绪
    前端打开面板时调用，可提前告知用户「AI 服务未配置」，避免用户白等
    """
    ready = is_api_key_ready()
    return success_response(
        message="成功",
        data={
            "name": "三角洲 AI 客服",
            "online": ready,
            "welcome": WELCOME_MESSAGE,
            "quick_questions": QUICK_QUESTIONS,
            "model": DEEPSEEK_MODEL,
            "notice": None if ready else "AI 客服暂未配置模型服务，请联系管理员配置 DeepSeek API Key。",
        },
    )


# ==================== 客服对话 ====================
@router.post("/customer-service")
def customer_service_chat(payload: ChatRequest):
    """
    客服对话接口（支持多轮）
    请求：{"message": "战绩怎么发布？", "history": [{"role": "user", "content": "..."}, ...]}
    成功：code=200, data={"success": true, "reply": "...", "model": "deepseek-chat", ...}
    失败：code=200, data={"success": false, "reply": "友好提示", "error_code": "AI_NOT_CONFIGURED"}
    """
    # ==================== 参数校验 ====================
    message = (payload.message or "").strip()
    if not message:
        return error_response(message="请输入你想咨询的问题", code=400)
    if len(message) > MAX_MESSAGE_LENGTH:
        return error_response(message=f"问题太长了，请控制在 {MAX_MESSAGE_LENGTH} 字以内", code=400)

    # ==================== 调用模型 ====================
    try:
        reply = chat_completion(_build_messages(payload))
    except LLMError as exc:
        # 预期内的失败：返回友好文案，前端气泡展示，不抛异常
        print(f"[AI客服] {exc.code}: {exc.detail}")
        return success_response(
            message=exc.user_message,
            data={
                "success": False,
                "reply": exc.user_message,
                "error_code": exc.code,
                "model": DEEPSEEK_MODEL,
                "create_time": _now_text(),
            },
        )
    except Exception as exc:  # 终极兜底，保证接口永不 500 崩给前端
        print(f"[AI客服] 未预期异常: {exc}")
        fallback = "AI 客服暂时不可用，请稍后重试。"
        return success_response(
            message=fallback,
            data={
                "success": False,
                "reply": fallback,
                "error_code": "AI_UNKNOWN_ERROR",
                "model": DEEPSEEK_MODEL,
                "create_time": _now_text(),
            },
        )

    # ==================== 返回成功 ====================
    return success_response(
        message="成功",
        data={
            "success": True,
            "reply": reply,
            "error_code": None,
            "model": DEEPSEEK_MODEL,
            "create_time": _now_text(),
        },
    )
