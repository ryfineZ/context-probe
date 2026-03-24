"""数据库模型"""

from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, Float, Integer, String, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from sqlalchemy import JSON


class Base(DeclarativeBase):
    """SQLAlchemy 基类"""

    pass


class Provider(Base):
    """模型提供商配置"""

    __tablename__ = "providers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    type: Mapped[str] = mapped_column(String(50), nullable=False)  # openai, anthropic, ollama
    base_url: Mapped[str | None] = mapped_column(String(500))
    model: Mapped[str] = mapped_column(String(255), nullable=False)
    config: Mapped[dict[str, Any] | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())


class TestResultRecord(Base):
    """测试结果记录"""

    __tablename__ = "test_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    provider_id: Mapped[int | None] = mapped_column(Integer)
    provider_name: Mapped[str] = mapped_column(String(255), nullable=False)
    test_type: Mapped[str] = mapped_column(String(50), nullable=False)  # boundary, needle, tps, stability
    params: Mapped[dict[str, Any] | None] = mapped_column(JSON)  # 测试参数
    results: Mapped[dict[str, Any] | None] = mapped_column(JSON)  # 测试结果
    success: Mapped[bool] = mapped_column(Integer, default=0)  # 0=False, 1=True
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
