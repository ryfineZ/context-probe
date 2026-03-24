"""FastAPI Web 应用"""

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from context_probe.storage import Repository
from context_probe.web.routes import router

# 前端静态文件目录
FRONTEND_DIR = Path(__file__).parent / "frontend" / "dist"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化数据库
    app.state.repository = Repository()
    await app.state.repository.init_db()
    yield
    # 关闭时清理
    await app.state.repository.close()


def create_app() -> FastAPI:
    """创建 FastAPI 应用"""
    app = FastAPI(
        title="Context-Probe",
        description="LLM 模型上下文窗口测试工具",
        version="0.1.0",
        lifespan=lifespan,
    )

    # CORS 配置
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 注册 API 路由
    app.include_router(router, prefix="/api")

    # 托管前端静态文件
    if FRONTEND_DIR.exists():
        # 挂载静态资源目录
        assets_dir = FRONTEND_DIR / "assets"
        if assets_dir.exists():
            app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

        # 所有非 API 路由返回 index.html (SPA 支持)
        @app.get("/{full_path:path}")
        async def serve_spa(full_path: str):
            """为 SPA 返回 index.html"""
            # 检查是否是静态文件请求
            file_path = FRONTEND_DIR / full_path
            if file_path.exists() and file_path.is_file():
                return FileResponse(str(file_path))
            # 否则返回 index.html
            return FileResponse(str(FRONTEND_DIR / "index.html"))

    return app


app = create_app()
