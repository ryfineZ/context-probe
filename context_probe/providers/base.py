"""Provider 基类"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class TestResult:
    """测试请求结果"""

    success: bool
    input_tokens: int
    output_tokens: int
    elapsed_seconds: float
    response: str
    error: str | None = None


@dataclass
class StreamChunk:
    """流式响应块"""

    content: str
    finish: bool = False


class BaseProvider(ABC):
    """模型提供商基类"""

    def __init__(self, name: str, base_url: str, model: str, api_key: str | None = None):
        self.name = name
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key

    @abstractmethod
    async def test_context(
        self,
        text: str,
        question: str = "请简要总结上面的内容，不超过20个字。",
        max_tokens: int = 50,
    ) -> TestResult:
        """发送测试请求

        Args:
            text: 上下文文本
            question: 提问内容
            max_tokens: 最大输出 token 数

        Returns:
            测试结果
        """
        pass

    @abstractmethod
    async def test_context_stream(
        self,
        text: str,
        question: str = "请简要总结上面的内容，不超过20个字。",
        max_tokens: int = 50,
    ) -> tuple[TestResult, list[str]]:
        """发送测试请求（流式）

        Returns:
            (测试结果, 流式响应块列表)
        """
        pass

    @abstractmethod
    async def close(self) -> None:
        """清理资源"""
        pass

    async def __aenter__(self) -> "BaseProvider":
        return self

    async def __aexit__(self, *args: object) -> None:
        await self.close()
