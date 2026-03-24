"""TPS 性能测试"""

import asyncio
import time
from dataclasses import dataclass

from rich.console import Console
from rich.table import Table

from context_probe.providers.base import BaseProvider
from context_probe.tests.boundary import generate_context_text

console = Console()


@dataclass
class TpsTestRun:
    """单次 TPS 测试结果"""

    char_count: int
    input_tokens: int
    output_tokens: int
    elapsed_seconds: float
    tps: float  # tokens per second (输出 token 速率)
    throughput: float  # 总 token 速率
    success: bool
    error: str | None = None


@dataclass
class TpsResult:
    """TPS 测试结果"""

    success: bool
    test_sizes: list[int]
    results: list[TpsTestRun]
    avg_tps: float
    avg_throughput: float


async def tps_test(
    provider: BaseProvider,
    test_sizes: list[int] | None = None,
    repeat: int = 1,
    verbose: bool = True,
) -> TpsResult:
    """执行 TPS 性能测试

    Args:
        provider: 模型提供商
        test_sizes: 测试的字符大小列表
        repeat: 每个大小重复测试次数
        verbose: 是否显示进度

    Returns:
        TPS 测试结果
    """
    if test_sizes is None:
        test_sizes = [10_000, 50_000, 100_000]

    results: list[TpsTestRun] = []

    if verbose:
        console.print(f"\n[bold cyan]开始 TPS 性能测试[/bold cyan]")
        console.print(f"  模型: {provider.name}")
        console.print(f"  测试大小: {[f'{s:,}' for s in test_sizes]} 字符")
        console.print()

    for size in test_sizes:
        for i in range(repeat):
            if verbose:
                console.print(f"  测试 {size:,} 字符 ({i + 1}/{repeat})...", end=" ")

            text = generate_context_text(size)

            # 使用流式请求测量首 token 时间和 TPS
            start_time = time.monotonic()
            result, chunks = await provider.test_context_stream(text, max_tokens=100)
            total_time = time.monotonic() - start_time

            if result.success and chunks:
                # 计算 TPS
                output_chars = sum(len(c) for c in chunks)
                # 估算 token 数（中文约 0.5 token/字符，英文约 0.25 token/字符）
                output_tokens_estimate = output_chars // 2 if output_chars > 0 else 0
                input_tokens_estimate = size // 2  # 输入 token 估算

                tps = output_tokens_estimate / total_time if total_time > 0 else 0
                throughput = (input_tokens_estimate + output_tokens_estimate) / total_time if total_time > 0 else 0

                run_result = TpsTestRun(
                    char_count=size,
                    input_tokens=input_tokens_estimate,
                    output_tokens=output_tokens_estimate,
                    elapsed_seconds=total_time,
                    tps=tps,
                    throughput=throughput,
                    success=True,
                )

                if verbose:
                    console.print(
                        f"[green]✓[/green] {total_time:.2f}s, TPS: {tps:.1f}"
                    )
            else:
                run_result = TpsTestRun(
                    char_count=size,
                    input_tokens=0,
                    output_tokens=0,
                    elapsed_seconds=total_time,
                    tps=0,
                    throughput=0,
                    success=False,
                    error=result.error,
                )

                if verbose:
                    console.print(f"[red]✗[/red] {result.error}")

            results.append(run_result)
            await asyncio.sleep(1)

    # 计算平均值
    successful_results = [r for r in results if r.success]
    if successful_results:
        avg_tps = sum(r.tps for r in successful_results) / len(successful_results)
        avg_throughput = sum(r.throughput for r in successful_results) / len(successful_results)
    else:
        avg_tps = 0
        avg_throughput = 0

    if verbose:
        console.print()
        table = Table(title="TPS 测试结果")
        table.add_column("输入大小", justify="right")
        table.add_column("输入 Tokens", justify="right")
        table.add_column("输出 Tokens", justify="right")
        table.add_column("耗时", justify="right")
        table.add_column("TPS", justify="right")
        table.add_column("吞吐量", justify="right")
        table.add_column("状态", justify="center")

        for r in results:
            status = "[green]✓[/green]" if r.success else "[red]✗[/red]"
            table.add_row(
                f"{r.char_count:,}",
                f"{r.input_tokens:,}",
                f"{r.output_tokens:,}",
                f"{r.elapsed_seconds:.2f}s",
                f"{r.tps:.1f}",
                f"{r.throughput:.1f}",
                status,
            )

        console.print(table)
        console.print()
        console.print(f"[bold]平均输出 TPS:[/bold] {avg_tps:.1f} tokens/s")
        console.print(f"[bold]平均吞吐量:[/bold] {avg_throughput:.1f} tokens/s")

    return TpsResult(
        success=len(successful_results) > 0,
        test_sizes=test_sizes,
        results=results,
        avg_tps=avg_tps,
        avg_throughput=avg_throughput,
    )