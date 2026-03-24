"""稳定性测试"""

import asyncio
from dataclasses import dataclass

from rich.console import Console
from rich.table import Table

from context_probe.providers.base import BaseProvider
from context_probe.tests.boundary import generate_context_text

console = Console()


@dataclass
class StabilityRun:
    """单次稳定性测试结果"""

    run_index: int
    success: bool
    elapsed_seconds: float
    input_tokens: int
    output_tokens: int
    response: str
    error: str | None = None


@dataclass
class StabilityResult:
    """稳定性测试结果"""

    success: bool
    total_runs: int
    successful_runs: int
    char_count: int
    results: list[StabilityRun]
    success_rate: float
    avg_elapsed: float
    elapsed_stddev: float


async def stability_test(
    provider: BaseProvider,
    char_count: int,
    repeat: int = 3,
    verbose: bool = True,
) -> StabilityResult:
    """执行稳定性测试

    Args:
        provider: 模型提供商
        char_count: 测试字符数
        repeat: 重复次数
        verbose: 是否显示进度

    Returns:
        稳定性测试结果
    """
    results: list[StabilityRun] = []

    if verbose:
        console.print(f"\n[bold cyan]开始稳定性测试[/bold cyan]")
        console.print(f"  模型: {provider.name}")
        console.print(f"  测试大小: {char_count:,} 字符")
        console.print(f"  重复次数: {repeat}")
        console.print()

    text = generate_context_text(char_count)

    for i in range(repeat):
        if verbose:
            console.print(f"  第 {i + 1}/{repeat} 次测试...", end=" ")

        result = await provider.test_context(text)

        run_result = StabilityRun(
            run_index=i + 1,
            success=result.success,
            elapsed_seconds=result.elapsed_seconds,
            input_tokens=result.input_tokens,
            output_tokens=result.output_tokens,
            response=result.response,
            error=result.error,
        )
        results.append(run_result)

        if verbose:
            status = "[green]✓[/green]" if result.success else "[red]✗[/red]"
            console.print(f"{status} {result.elapsed_seconds:.2f}s")

        await asyncio.sleep(1)

    successful_runs = sum(1 for r in results if r.success)
    success_rate = successful_runs / repeat if repeat > 0 else 0

    # 计算耗时统计
    elapsed_times = [r.elapsed_seconds for r in results]
    avg_elapsed = sum(elapsed_times) / len(elapsed_times) if elapsed_times else 0
    if len(elapsed_times) > 1:
        variance = sum((t - avg_elapsed) ** 2 for t in elapsed_times) / len(elapsed_times)
        elapsed_stddev = variance**0.5
    else:
        elapsed_stddev = 0

    if verbose:
        console.print()
        table = Table(title="稳定性测试结果")
        table.add_column("测试序号", justify="center")
        table.add_column("状态", justify="center")
        table.add_column("耗时", justify="right")
        table.add_column("输入 Tokens", justify="right")
        table.add_column("输出 Tokens", justify="right")
        table.add_column("响应预览", style="dim")

        for r in results:
            status = "[green]✓[/green]" if r.success else "[red]✗[/red]"
            response_preview = r.response[:30] + "..." if len(r.response) > 30 else r.response
            table.add_row(
                str(r.run_index),
                status,
                f"{r.elapsed_seconds:.2f}s",
                f"{r.input_tokens:,}" if r.input_tokens else "-",
                f"{r.output_tokens:,}" if r.output_tokens else "-",
                response_preview,
            )

        console.print(table)
        console.print()
        console.print(f"[bold]成功率:[/bold] {success_rate:.1%} ({successful_runs}/{repeat})")
        console.print(f"[bold]平均耗时:[/bold] {avg_elapsed:.2f}s")
        console.print(f"[bold]耗时标准差:[/bold] {elapsed_stddev:.2f}s")

    return StabilityResult(
        success=success_rate >= 0.8,  # 80% 成功率
        total_runs=repeat,
        successful_runs=successful_runs,
        char_count=char_count,
        results=results,
        success_rate=success_rate,
        avg_elapsed=avg_elapsed,
        elapsed_stddev=elapsed_stddev,
    )