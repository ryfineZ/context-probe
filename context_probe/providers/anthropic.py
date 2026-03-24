"""Anthropic Claude API Provider"""

import time
from typing import Any

import httpx

from context_probe.providers.base import BaseProvider, TestResult


class AnthropicProvider(BaseProvider):
    """Anthropic Claude API Provider"""

    def __init__(
        self,
        name: str,
        base_url: str = "https://api.anthropic.com",
        model: str = "claude-3-5-sonnet-20241022",
        api_key: str | None = None,
        timeout: float = 300.0,
        **kwargs: Any,
    ):
        super().__init__(name, base_url, model, api_key)
        self.timeout = timeout
        self._client: httpx.AsyncClient | None = None

    @property
    def client(self) -> httpx.AsyncClient:
        if self._client is None:
            headers = {
                "Content-Type": "application/json",
                "anthropic-version": "2023-06-01",
            }
            if self.api_key:
                headers["x-api-key"] = self.api_key

            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                headers=headers,
                timeout=httpx.Timeout(self.timeout),
            )
        return self._client

    async def test_context(
        self,
        text: str,
        question: str = "请简要总结上面的内容，不超过20个字。",
        max_tokens: int = 50,
    ) -> TestResult:
        """发送测试请求"""
        start_time = time.monotonic()

        try:
            payload = {
                "model": self.model,
                "max_tokens": max_tokens,
                "messages": [
                    {"role": "user", "content": f"{text}\n\n{question}"}
                ],
            }

            response = await self.client.post("/v1/messages", json=payload)
            elapsed = time.monotonic() - start_time

            if response.status_code != 200:
                return TestResult(
                    success=False,
                    input_tokens=0,
                    output_tokens=0,
                    elapsed_seconds=elapsed,
                    response="",
                    error=f"HTTP {response.status_code}: {response.text[:500]}",
                )

            data = response.json()

            # 提取响应内容
            content_blocks = data.get("content", [])
            content = ""
            for block in content_blocks:
                if block.get("type") == "text":
                    content += block.get("text", "")

            # 提取 token 使用量
            usage = data.get("usage", {})
            input_tokens = usage.get("input_tokens", 0)
            output_tokens = usage.get("output_tokens", 0)

            return TestResult(
                success=True,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                elapsed_seconds=elapsed,
                response=content,
            )

        except httpx.TimeoutException:
            elapsed = time.monotonic() - start_time
            return TestResult(
                success=False,
                input_tokens=0,
                output_tokens=0,
                elapsed_seconds=elapsed,
                response="",
                error="Request timeout",
            )
        except Exception as e:
            elapsed = time.monotonic() - start_time
            return TestResult(
                success=False,
                input_tokens=0,
                output_tokens=0,
                elapsed_seconds=elapsed,
                response="",
                error=str(e),
            )

    async def test_context_stream(
        self,
        text: str,
        question: str = "请简要总结上面的内容，不超过20个字。",
        max_tokens: int = 50,
    ) -> tuple[TestResult, list[str]]:
        """发送测试请求（流式）- Anthropic 使用 SSE 格式"""
        import json

        start_time = time.monotonic()
        chunks: list[str] = []

        try:
            payload = {
                "model": self.model,
                "max_tokens": max_tokens,
                "messages": [
                    {"role": "user", "content": f"{text}\n\n{question}"}
                ],
                "stream": True,
            }

            async with self.client.stream("POST", "/v1/messages", json=payload) as response:
                if response.status_code != 200:
                    elapsed = time.monotonic() - start_time
                    text_content = await response.aread()
                    return (
                        TestResult(
                            success=False,
                            input_tokens=0,
                            output_tokens=0,
                            elapsed_seconds=elapsed,
                            response="",
                            error=f"HTTP {response.status_code}: {text_content.decode()[:500]}",
                        ),
                        chunks,
                    )

                full_content = ""
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        data_str = line[6:]
                        try:
                            data = json.loads(data_str)
                            if data.get("type") == "content_block_delta":
                                delta = data.get("delta", {})
                                text_delta = delta.get("text", "")
                                if text_delta:
                                    full_content += text_delta
                                    chunks.append(text_delta)
                        except json.JSONDecodeError:
                            continue

            elapsed = time.monotonic() - start_time

            return (
                TestResult(
                    success=True,
                    input_tokens=0,
                    output_tokens=0,
                    elapsed_seconds=elapsed,
                    response=full_content,
                ),
                chunks,
            )

        except httpx.TimeoutException:
            elapsed = time.monotonic() - start_time
            return (
                TestResult(
                    success=False,
                    input_tokens=0,
                    output_tokens=0,
                    elapsed_seconds=elapsed,
                    response="",
                    error="Request timeout",
                ),
                chunks,
            )
        except Exception as e:
            elapsed = time.monotonic() - start_time
            return (
                TestResult(
                    success=False,
                    input_tokens=0,
                    output_tokens=0,
                    elapsed_seconds=elapsed,
                    response="",
                    error=str(e),
                ),
                chunks,
            )

    async def close(self) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None
