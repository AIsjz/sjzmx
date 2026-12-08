from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
import os

# 导入数据库初始化函数和所有模型
from app.core.database import init_db
from app.models import User, Record, RecordImage, RecordLike, RecordCollect, MapCategory, Comment, Notification

# 导入所有路由
from app.routers.user import router as auth_router
from app.routers.records import router as records_router
from app.routers.notification import router as notification_router
from app.routers.chat import router as chat_router  # 🆕 三角洲 AI 客服

app = FastAPI(
    title="三角洲行动 API",
    version="v1.0.0"
)

# ==================== 🌟 核心修复：CORS 跨域配置 ====================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      # 允许所有前端域名（包括 localhost:5173）
    allow_credentials=True,   # 允许携带 Cookie
    allow_methods=["*"],      # 🌟 允许所有方法，包括 OPTIONS、POST、GET 等
    allow_headers=["*"],      # 允许所有请求头，包括 Authorization
)

# ==================== 挂载静态资源 ====================
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# ==================== 初始化数据库 ====================
init_db()

# ==================== 注册路由 ====================
app.include_router(auth_router)
app.include_router(records_router)
app.include_router(notification_router)
app.include_router(chat_router)  # 🆕 注册 AI 客服路由 /api/chat/customer-service


@app.get("/api/health", tags=["系统"])
async def health():
    return {"status": "running", "message": "Welcome to Delta Force Share API"}


# ==================== 托管前端构建产物（生产部署，前后端同一个端口） ====================
# server/app/core/main.py -> 上三级得到 server 目录，再上一级是项目根目录
SERVER_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROJECT_DIR = os.path.dirname(SERVER_DIR)
DIST_DIR = os.path.join(PROJECT_DIR, "web", "dist")

if os.path.isdir(DIST_DIR):
    _assets_dir = os.path.join(DIST_DIR, "assets")
    if os.path.isdir(_assets_dir):
        app.mount("/assets", StaticFiles(directory=_assets_dir), name="assets")

    # 这些前缀属于后端接口/静态资源，绝不能回退到 index.html，否则前端拿到 HTML 会误判为“请求失败”
    _API_PREFIXES = ("api", "static", "docs", "redoc", "openapi.json")

    @app.get("/{full_path:path}", include_in_schema=False)
    async def spa_fallback(full_path: str):
        """静态文件存在就返回文件，否则回退 index.html（支持 history 路由刷新）"""
        first_seg = full_path.split("/")[0]
        if first_seg in _API_PREFIXES:
            return JSONResponse(
                status_code=404,
                content={"code": 404, "message": f"接口不存在：/{full_path}", "data": None},
            )
        if full_path:
            candidate = os.path.join(DIST_DIR, full_path)
            if os.path.isfile(candidate):
                return FileResponse(candidate)
        return FileResponse(os.path.join(DIST_DIR, "index.html"))
else:
    @app.get("/")
    async def root():
        return {
            "status": "running",
            "message": "前端产物未构建，请先在 web 目录执行 npm run build",
        }
