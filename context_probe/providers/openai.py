"""OpenAI 兼容 API Provider"""

import json
import time
from typing import Any

import httpx

from context_probe.providers.base import BaseProvider, StreamChunk, TestResult


class OpenAIProvider(BaseProvider):
    """OpenAI 兼容 API Provider

    支持所有 OpenAI 兼容的 API，包括：
    - OpenAI 官方 API
    - Azure OpenAI
    - 各种开源模型 API (vLLM, TGI 等)
    """

    def __init__(
        self,
        name: str,
        base_url: str,
        model: str,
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
            headers = {"Content-Type": "application/json"}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"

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
            messages = [
                {"role": "user", "content": f"{text}\n\n{question}"},
            ]

            payload = {
                "model": self.model,
                "messages": messages,
                "max_tokens": max_tokens,
                "temperature": 0.1,
            }

            response = await self.client.post("/chat/completions", json=payload)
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
            content = data.get("choices", [{}])[0].get("message", {}).get("content", "")

            # 提取 token 使用量
            usage = data.get("usage", {})
            input_tokens = usage.get("prompt_tokens", 0)
            output_tokens = usage.get("completion_tokens", 0)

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
        """发送测试请求（流式）"""
        start_time = time.monotonic()
        chunks: list[str] = []

        try:
            messages = [
                {"role": "user", "content": f"{text}\n\n{question}"},
            ]

            payload = {
                "model": self.model,
                "messages": messages,
                "max_tokens": max_tokens,
                "temperature": 0.1,
                "stream": True,
            }

            async with self.client.stream("POST", "/chat/completions", json=payload) as response:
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
                        if data_str == "[DONE]":
                            break

                        try:
                            data = json.loads(data_str)
                            delta = data.get("choices", [{}])[0].get("delta", {})
                            content = delta.get("content", "")
                            if content:
                                full_content += content
                                chunks.append(content)
                        except json.JSONDecodeError:
                            continue

            elapsed = time.monotonic() - start_time

            # 流式响应通常不返回 token 使用量，需要估算
            return (
                TestResult(
                    success=True,
                    input_tokens=0,  # 无法获取
                    output_tokens=0,  # 无法获取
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
