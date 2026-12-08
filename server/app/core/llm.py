# DeepSeek 大模型调用封装 —— 统一处理鉴权、超时、异常与友好错误提示
# 说明：项目沿用 app/core/config.py 中已有的 DEEPSEEK_BASE_URL / DEEPSEEK_MODEL / DEEPSEEK_API_KEY
#      不新增第二套配置，避免出现两处 Key 不一致的问题

import httpx  # 异步/同步 HTTP 客户端，项目 requirements.txt 中已包含

from app.core.config import DEEPSEEK_BASE_URL, DEEPSEEK_MODEL, DEEPSEEK_API_KEY

# ==================== 基础参数 ====================
REQUEST_TIMEOUT = 60.0  # 大模型首字返回较慢，超时给到 60 秒

# 仓库里默认的占位 Key，命中即视为「未配置」
PLACEHOLDER_API_KEYS = {
    "",
    "your-deepseek-api-key",
    "your_api_key",
    "your-api-key",
    "sk-xxx",
    "sk-your-key",
}


# ==================== 统一异常 ====================
class LLMError(Exception):
    """模型调用相关异常 —— 携带业务码、日志用详情与面向用户的友好文案"""

    def __init__(self, code: str, detail: str, user_message: str):
        super().__init__(detail)
        self.code = code                # 业务错误码，前端据此判断提示类型
        self.detail = detail            # 内部细节，只用于日志排查
        self.user_message = user_message  # 直接展示给用户的中文提示


# ==================== API Key 校验 ====================
def is_api_key_ready() -> bool:
    """判断是否已配置可用的 DeepSeek API Key（占位值视为未配置）"""
    key = (DEEPSEEK_API_KEY or "").strip()
    if not key:
        return False
    if key.lower() in PLACEHOLDER_API_KEYS:
        return False
    # 常见的「your-xxx」「请输入」之类占位写法
    if key.lower().startswith("your") or key.lower().startswith("请"):
        return False
    # DeepSeek 正式 Key 形如 sk-xxxxxxxx，长度明显偏短的也视为占位
    if len(key) < 20:
        return False
    return True


# ==================== 请求地址拼装 ====================
def build_chat_completions_url() -> str:
    """
    拼装 OpenAI 兼容的 /chat/completions 地址
    DEEPSEEK_BASE_URL = "https://api.deepseek.com" 时需补 /v1；
    DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1" 时直接拼 /chat/completions
    """
    base = (DEEPSEEK_BASE_URL or "https://api.deepseek.com").strip().rstrip("/")
    if base.endswith("/v1") or "/v1/" in base:
        return f"{base}/chat/completions"
    return f"{base}/v1/chat/completions"


# ==================== 对话补全 ====================
def chat_completion(messages: list, temperature: float = 0.7, max_tokens: int = 800) -> str:
    """
    调用 DeepSeek 对话补全接口，返回助手回复文本

    参数：
        messages: OpenAI 格式消息列表 [{"role": "system/user/assistant", "content": "..."}]
        temperature: 随机性，客服场景取 0.7（自然但不发散）
        max_tokens: 单次回复上限，避免长篇输出

    异常：
        统一抛出 LLMError，由路由层转换为 code=200 的友好业务响应，不会出现未捕获异常
    """
    if not is_api_key_ready():
        raise LLMError(
            code="AI_NOT_CONFIGURED",
            detail="DEEPSEEK_API_KEY 仍为占位值或未填写",
            user_message="AI 客服暂未接入模型服务：系统还没有配置有效的 DeepSeek API Key，请联系管理员在 server/app/core/config.py 中填写 DEEPSEEK_API_KEY 后再试。",
        )

    url = build_chat_completions_url()
    headers = {
        "Authorization": f"Bearer {(DEEPSEEK_API_KEY or '').strip()}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": DEEPSEEK_MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": False,
    }

    try:
        with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
            resp = client.post(url, headers=headers, json=payload)
    except httpx.TimeoutException:
        raise LLMError(
            code="AI_TIMEOUT",
            detail=f"请求 {url} 超时（{REQUEST_TIMEOUT}s）",
            user_message="AI 客服响应超时了，请稍后重试或换个问法。",
        )
    except httpx.HTTPError as exc:
        raise LLMError(
            code="AI_NETWORK_ERROR",
            detail=f"网络异常: {exc}",
            user_message="AI 客服网络连接失败，请检查服务器网络后重试。",
        )
    except Exception as exc:  # 兜底，避免任何未捕获异常穿出接口
        raise LLMError(
            code="AI_UNKNOWN_ERROR",
            detail=f"未知异常: {exc}",
            user_message="AI 客服暂时不可用，请稍后重试。",
        )

    # ==================== 上游状态码处理 ====================
    if resp.status_code in (401, 403):
        raise LLMError(
            code="AI_AUTH_ERROR",
            detail=f"上游返回 {resp.status_code}: {resp.text[:300]}",
            user_message="AI 客服鉴权失败：DeepSeek API Key 无效或已过期，请管理员更新配置。",
        )
    if resp.status_code == 429:
        raise LLMError(
            code="AI_RATE_LIMIT",
            detail=f"上游返回 429: {resp.text[:300]}",
            user_message="AI 客服当前咨询人数较多（触发限流），请稍后再试。",
        )
    if resp.status_code != 200:
        raise LLMError(
            code="AI_SERVICE_ERROR",
            detail=f"上游返回 {resp.status_code}: {resp.text[:300]}",
            user_message="AI 客服服务暂时异常，请稍后重试。",
        )

    # ==================== 解析结果 ====================
    try:
        data = resp.json()
        reply = data["choices"][0]["message"]["content"]
    except Exception as exc:
        raise LLMError(
            code="AI_BAD_RESPONSE",
            detail=f"解析失败: {exc} / {resp.text[:300]}",
            user_message="AI 客服返回内容解析失败，请稍后重试。",
        )

    reply = (reply or "").strip()
    if not reply:
        raise LLMError(
            code="AI_EMPTY_REPLY",
            detail="上游返回空内容",
            user_message="AI 客服这次没有组织好回答，请重新提问试试。",
        )
    return reply
