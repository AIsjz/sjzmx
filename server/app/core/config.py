# 项目配置文件 —— 集中管理所有配置项，避免硬编码

# ==================== 数据库配置 ====================
DATABASE_URL = "mysql+pymysql://root:root@127.0.0.1:3306/xmdp"

# ==================== JWT 配置 ====================
SECRET_KEY = "your-super-secret-key-please-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # Token 有效期设为 7 天
# ==================== DeepSeek AI 配置 ====================
# DeepSeek API 地址（🆕 代码中会自动拼接 /v1 后缀）
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
# DeepSeek 模型名称
DEEPSEEK_MODEL = "deepseek-chat"
# DeepSeek API Key（需要替换为自己的 Key）
DEEPSEEK_API_KEY = "your-deepseek-api-key"
# ==================== Redis 配置 ====================
