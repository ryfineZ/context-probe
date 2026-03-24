"""数据访问层"""

from datetime import datetime
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from context_probe.storage.models import Base, Provider, TestResultRecord


class Repository:
    """数据存储仓库"""

    def __init__(self, database_url: str = "sqlite+aiosqlite:///./context_probe.db"):
        self.database_url = database_url
        self.engine = create_async_engine(database_url, echo=False)
        self.async_session = sessionmaker(
            self.engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )

    async def init_db(self) -> None:
        """初始化数据库"""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def close(self) -> None:
        """关闭连接"""
        await self.engine.dispose()

    async def save_provider(self, provider: Provider) -> Provider:
        """保存提供商配置"""
        async with self.async_session() as session:
            session.add(provider)
            await session.commit()
            await session.refresh(provider)
            return provider

    async def get_providers(self) -> list[Provider]:
        """获取所有提供商"""
        async with self.async_session() as session:
            result = await session.execute(select(Provider))
            return list(result.scalars().all())

    async def get_provider(self, provider_id: int) -> Provider | None:
        """获取单个提供商"""
        async with self.async_session() as session:
            result = await session.execute(select(Provider).where(Provider.id == provider_id))
            return result.scalar_one_or_none()

    async def save_test_result(
        self,
        provider_name: str,
        test_type: str,
        params: dict[str, Any],
        results: dict[str, Any],
        success: bool,
        provider_id: int | None = None,
    ) -> TestResultRecord:
        """保存测试结果"""
        async with self.async_session() as session:
            record = TestResultRecord(
                provider_id=provider_id,
                provider_name=provider_name,
                test_type=test_type,
                params=params,
                results=results,
                success=success,
            )
            session.add(record)
            await session.commit()
            await session.refresh(record)
            return record

    async def get_test_results(
        self,
        provider_name: str | None = None,
        test_type: str | None = None,
        limit: int = 100,
    ) -> list[TestResultRecord]:
        """获取测试结果"""
        async with self.async_session() as session:
            query = select(TestResultRecord).order_by(TestResultRecord.created_at.desc())

            if provider_name:
                query = query.where(TestResultRecord.provider_name == provider_name)
            if test_type:
                query = query.where(TestResultRecord.test_type == test_type)

            query = query.limit(limit)
            result = await session.execute(query)
            return list(result.scalars().all())

    async def get_test_result(self, result_id: int) -> TestResultRecord | None:
        """获取单个测试结果"""
        async with self.async_session() as session:
            result = await session.execute(
                select(TestResultRecord).where(TestResultRecord.id == result_id)
            )
            return result.scalar_one_or_none()

    async def delete_test_result(self, result_id: int) -> bool:
        """删除测试结果"""
        async with self.async_session() as session:
            record = await session.get(TestResultRecord, result_id)
            if record:
                await session.delete(record)
                await session.commit()
                return True
            return False
