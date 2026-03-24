"""API 路由"""

import asyncio
import json
from typing import Any

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from pydantic import BaseModel

from context_probe.config import ProviderConfig
from context_probe.providers import create_provider
from context_probe.providers.base import BaseProvider
from context_probe.report import generate_json_report, generate_markdown_report
from context_probe.storage import Repository
from context_probe.tests import find_boundary, needle_test, stability_test, tps_test

router = APIRouter()


# ============== 请求/响应模型 ==============

class ProviderCreate(BaseModel):
    """创建提供商请求"""
    name: str
    type: str
    base_url: str
    model: str
    api_key: str | None = None


class TestRequest(BaseModel):
    """测试请求"""
    provider: ProviderCreate
    tests: list[str] = ["boundary"]
    params: dict[str, Any] = {}


class BoundaryTestRequest(BaseModel):
    """边界测试请求"""
    provider: ProviderCreate
    min_chars: int = 10000
    max_chars: int = 500000
    tolerance: int = 1000


class NeedleTestRequest(BaseModel):
    """Needle 测试请求"""
    provider: ProviderCreate
    char_count: int = 50000
    positions: list[float] = [0.1, 0.5, 0.9]
    needle: str = "The secret code is: PROBE-2024-ALPHA"


class TpsTestRequest(BaseModel):
    """TPS 测试请求"""
    provider: ProviderCreate
    test_sizes: list[int] = [10000, 50000, 100000]


class StabilityTestRequest(BaseModel):
    """稳定性测试请求"""
    provider: ProviderCreate
    char_count: int = 50000
    repeat: int = 3


# ============== Provider API ==============

@router.get("/providers")
async def list_providers() -> list[dict[str, Any]]:
    """获取已保存的提供商列表"""
    repository: Repository = router.app.state.repository
    providers = await repository.get_providers()
    return [
        {
            "id": p.id,
            "name": p.name,
            "type": p.type,
            "base_url": p.base_url,
            "model": p.model,
            "created_at": p.created_at.isoformat(),
        }
        for p in providers
    ]


@router.post("/providers")
async def create_provider_config(provider: ProviderCreate) -> dict[str, Any]:
    """创建新的提供商配置"""
    from context_probe.storage.models import Provider

    repository: Repository = router.app.state.repository
    p = Provider(
        name=provider.name,
        type=provider.type,
        base_url=provider.base_url,
        model=provider.model,
        config={"api_key": provider.api_key} if provider.api_key else None,
    )
    saved = await repository.save_provider(p)
    return {"id": saved.id, "name": saved.name}


# ============== Test API ==============

def _create_provider_from_request(req: ProviderCreate) -> BaseProvider:
    """从请求创建 Provider"""
    return create_provider(
        provider_type=req.type,
        name=req.name,
        base_url=req.base_url,
        model=req.model,
        api_key=req.api_key,
    )


@router.post("/tests/boundary")
async def run_boundary_test(request: BoundaryTestRequest) -> dict[str, Any]:
    """运行边界测试"""
    provider = _create_provider_from_request(request.provider)

    async with provider:
        result = await find_boundary(
            provider=provider,
            min_chars=request.min_chars,
            max_chars=request.max_chars,
            tolerance=request.tolerance,
            verbose=False,
        )

    return {
        "success": result.success,
        "max_chars": result.max_chars,
        "max_tokens_estimate": result.max_tokens_estimate,
        "iterations": result.iterations,
        "details": result.details,
    }


@router.post("/tests/needle")
async def run_needle_test(request: NeedleTestRequest) -> dict[str, Any]:
    """运行 Needle in a Haystack 测试"""
    provider = _create_provider_from_request(request.provider)

    async with provider:
        result = await needle_test(
            provider=provider,
            char_count=request.char_count,
            positions=request.positions,
            needle=request.needle,
            verbose=False,
        )

    return {
        "success": result.success,
        "accuracy": result.accuracy,
        "total_tests": result.total_tests,
        "successful_tests": result.successful_tests,
        "char_count": result.char_count,
        "needle": result.needle,
        "results": [
            {
                "position": r.position,
                "success": r.success,
                "response": r.response,
                "elapsed": r.elapsed,
            }
            for r in result.results
        ],
    }


@router.post("/tests/tps")
async def run_tps_test(request: TpsTestRequest) -> dict[str, Any]:
    """运行 TPS 测试"""
    provider = _create_provider_from_request(request.provider)

    async with provider:
        result = await tps_test(
            provider=provider,
            test_sizes=request.test_sizes,
            verbose=False,
        )

    return {
        "success": result.success,
        "avg_tps": result.avg_tps,
        "avg_throughput": result.avg_throughput,
        "test_sizes": result.test_sizes,
        "results": [
            {
                "char_count": r.char_count,
                "input_tokens": r.input_tokens,
                "output_tokens": r.output_tokens,
                "elapsed_seconds": r.elapsed_seconds,
                "tps": r.tps,
                "throughput": r.throughput,
                "success": r.success,
            }
            for r in result.results
        ],
    }


@router.post("/tests/stability")
async def run_stability_test(request: StabilityTestRequest) -> dict[str, Any]:
    """运行稳定性测试"""
    provider = _create_provider_from_request(request.provider)

    async with provider:
        result = await stability_test(
            provider=provider,
            char_count=request.char_count,
            repeat=request.repeat,
            verbose=False,
        )

    return {
        "success": result.success,
        "success_rate": result.success_rate,
        "total_runs": result.total_runs,
        "successful_runs": result.successful_runs,
        "avg_elapsed": result.avg_elapsed,
        "elapsed_stddev": result.elapsed_stddev,
        "char_count": result.char_count,
        "results": [
            {
                "run_index": r.run_index,
                "success": r.success,
                "elapsed_seconds": r.elapsed_seconds,
                "input_tokens": r.input_tokens,
                "output_tokens": r.output_tokens,
            }
            for r in result.results
        ],
    }


# ============== Reports API ==============

@router.get("/reports")
async def list_reports(
    provider_name: str | None = None,
    test_type: str | None = None,
    limit: int = 50,
) -> list[dict[str, Any]]:
    """获取测试报告列表"""
    repository: Repository = router.app.state.repository
    results = await repository.get_test_results(
        provider_name=provider_name,
        test_type=test_type,
        limit=limit,
    )
    return [
        {
            "id": r.id,
            "provider_name": r.provider_name,
            "test_type": r.test_type,
            "success": r.success,
            "created_at": r.created_at.isoformat(),
        }
        for r in results
    ]


@router.get("/reports/{report_id}")
async def get_report(report_id: int) -> dict[str, Any]:
    """获取单个报告详情"""
    repository: Repository = router.app.state.repository
    result = await repository.get_test_result(report_id)
    if not result:
        raise HTTPException(status_code=404, detail="Report not found")

    return {
        "id": result.id,
        "provider_name": result.provider_name,
        "test_type": result.test_type,
        "params": result.params,
        "results": result.results,
        "success": result.success,
        "created_at": result.created_at.isoformat(),
    }


@router.delete("/reports/{report_id}")
async def delete_report(report_id: int) -> dict[str, Any]:
    """删除报告"""
    repository: Repository = router.app.state.repository
    deleted = await repository.delete_test_result(report_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Report not found")
    return {"deleted": True}


# ============== WebSocket 实时进度 ==============

class ConnectionManager:
    """WebSocket 连接管理器"""

    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_progress(self, websocket: WebSocket, data: dict[str, Any]):
        await websocket.send_json(data)


manager = ConnectionManager()


@router.websocket("/ws/test")
async def websocket_test(websocket: WebSocket):
    """WebSocket 测试接口 - 实时进度"""
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            request = json.loads(data)

            # 解析请求
            provider_config = ProviderCreate(**request["provider"])
            tests = request.get("tests", ["boundary"])

            provider = _create_provider_from_request(provider_config)

            async with provider:
                # 发送开始消息
                await websocket.send_json({
                    "type": "start",
                    "tests": tests,
                })

                results = {}

                # 边界测试
                if "boundary" in tests:
                    await websocket.send_json({
                        "type": "test_start",
                        "test": "boundary",
                    })

                    result = await find_boundary(
                        provider=provider,
                        min_chars=request.get("min_chars", 10000),
                        max_chars=request.get("max_chars", 500000),
                        tolerance=request.get("tolerance", 1000),
                        verbose=False,
                    )

                    # 发送进度
                    for detail in result.details:
                        await websocket.send_json({
                            "type": "progress",
                            "test": "boundary",
                            "data": detail,
                        })

                    await websocket.send_json({
                        "type": "test_complete",
                        "test": "boundary",
                        "result": {
                            "success": result.success,
                            "max_chars": result.max_chars,
                            "max_tokens_estimate": result.max_tokens_estimate,
                        },
                    })
                    results["boundary"] = {
                        "success": result.success,
                        "max_chars": result.max_chars,
                        "max_tokens_estimate": result.max_tokens_estimate,
                    }

                # Needle 测试
                if "needle" in tests:
                    await websocket.send_json({
                        "type": "test_start",
                        "test": "needle",
                    })

                    char_count = results.get("boundary", {}).get("max_chars", 50000)
                    result = await needle_test(
                        provider=provider,
                        char_count=min(char_count, 100000),
                        positions=request.get("positions", [0.1, 0.5, 0.9]),
                        needle=request.get("needle", "The secret code is: PROBE-2024-ALPHA"),
                        verbose=False,
                    )

                    for r in result.results:
                        await websocket.send_json({
                            "type": "progress",
                            "test": "needle",
                            "data": {
                                "position": r.position,
                                "success": r.success,
                            },
                        })

                    await websocket.send_json({
                        "type": "test_complete",
                        "test": "needle",
                        "result": {
                            "success": result.success,
                            "accuracy": result.accuracy,
                        },
                    })
                    results["needle"] = {"success": result.success, "accuracy": result.accuracy}

                # 完成消息
                await websocket.send_json({
                    "type": "complete",
                    "results": results,
                })

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        await websocket.send_json({
            "type": "error",
            "message": str(e),
        })
        manager.disconnect(websocket)
