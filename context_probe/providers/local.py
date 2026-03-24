"""Ollama / vLLM 本地模型 Provider"""

import json
import time
from typing import Any

import httpx

from context_probe.providers.base import BaseProvider, TestResult


class LocalProvider(BaseProvider):
    """本地模型 Provider

    支持：
    - Ollama API
    - vLLM API (OpenAI 兼容)
    - 其他本地部署的模型 API
    """

    def __init__(
        self,
        name: str,
        base_url: str,
        model: str,
        provider_type: str = "ollama",  # ollama, vllm
        timeout: float = 600.0,  # 本地模型可能更慢
        **kwargs: Any,
    ):
        super().__init__(name, base_url, model, None)
        self.provider_type = provider_type
        self.timeout = timeout
        self._client: httpx.AsyncClient | None = None

    @property
    def client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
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
            if self.provider_type == "ollama":
                result = await self._test_ollama(text, question, max_tokens, start_time)
            else:
                result = await self._test_openai_compatible(text, question, max_tokens, start_time)
            return result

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

    async def _test_ollama(
        self, text: str, question: str, max_tokens: int, start_time: float
    ) -> TestResult:
        """Ollama API 格式"""
        payload = {
            "model": self.model,
            "prompt": f"{text}\n\n{question}",
            "stream": False,
            "options": {
                "num_predict": max_tokens,
                "temperature": 0.1,
            },
        }

        response = await self.client.post("/api/generate", json=payload)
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
        content = data.get("response", "")

        # Ollama 返回的 token 统计
        eval_count = data.get("eval_count", 0)  # 输出 tokens
        prompt_eval_count = data.get("prompt_eval_count", 0)  # 输入 tokens

        return TestResult(
            success=True,
            input_tokens=prompt_eval_count,
            output_tokens=eval_count,
            elapsed_seconds=elapsed,
            response=content,
        )

    async def _test_openai_compatible(
        self, text: str, question: str, max_tokens: int, start_time: float
    ) -> TestResult:
        """OpenAI 兼容格式 (vLLM 等)"""
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": f"{text}\n\n{question}"}],
            "max_tokens": max_tokens,
            "temperature": 0.1,
        }

        response = await self.client.post("/v1/chat/completions", json=payload)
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
        content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        usage = data.get("usage", {})

        return TestResult(
            success=True,
            input_tokens=usage.get("prompt_tokens", 0),
            output_tokens=usage.get("completion_tokens", 0),
            elapsed_seconds=elapsed,
            response=content,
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
            if self.provider_type == "ollama":
                result, chunks = await self._test_ollama_stream(text, question, max_tokens, start_time)
            else:
                result, chunks = await self._test_openai_stream(text, question, max_tokens, start_time)
            return result, chunks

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

    async def _test_ollama_stream(
        self, text: str, question: str, max_tokens: int, start_time: float
    ) -> tuple[TestResult, list[str]]:
        """Ollama 流式 API"""
        chunks: list[str] = []

        payload = {
            "model": self.model,
            "prompt": f"{text}\n\n{question}",
            "stream": True,
            "options": {
                "num_predict": max_tokens,
                "temperature": 0.1,
            },
        }

        full_content = ""
        async with self.client.stream("POST", "/api/generate", json=payload) as response:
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

            async for line in response.aiter_lines():
                try:
                    data = json.loads(line)
                    if "response" in data:
                        content = data["response"]
                        full_content += content
                        chunks.append(content)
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

    async def _test_openai_stream(
        self, text: str, question: str, max_tokens: int, start_time: float
    ) -> tuple[TestResult, list[str]]:
        """OpenAI 兼容流式 API"""
        chunks: list[str] = []

        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": f"{text}\n\n{question}"}],
            "max_tokens": max_tokens,
            "temperature": 0.1,
            "stream": True,
        }

        full_content = ""
        async with self.client.stream("POST", "/v1/chat/completions", json=payload) as response:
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

    async def close(self) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None


# 别名
OllamaProvider = LocalProvider
VLLMProvider = LocalProvider
