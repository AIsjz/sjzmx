# 启动脚本 —— 一键启动后端服务

import uvicorn  # ASGI 服务器

if __name__ == "__main__":
    # 启动 FastAPI 应用
    uvicorn.run(
        "app.core.main:app",  # 指向 main.py 中的 app 实例
        host="0.0.0.0",  # 允许外部访问（0.0.0.0 表示所有网卡）
        port=8000,  # 端口号
        reload=True  # 开发模式：代码修改后自动重启
    )