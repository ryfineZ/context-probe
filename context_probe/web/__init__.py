"""Web 模块"""

from context_probe.web.app import app, create_app
from context_probe.web.routes import router

__all__ = ["app", "create_app", "router"]
