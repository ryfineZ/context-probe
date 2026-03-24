"""位置检索测试 - Needle in a Haystack"""

import asyncio
import random
import string
from dataclasses import dataclass

from rich.console import Console
from rich.progress import Progress
from rich.table import Table

from context_probe.providers.base import BaseProvider

console = Console()


@dataclass
class NeedlePositionResult:
    """单个位置的测试结果"""

    position: float  # 位置比例 (0-1)
    success: bool
    response: str
    elapsed: float
    error: str | None = None


@dataclass
class NeedleResult:
    """Needle in a Haystack 测试结果"""

    success: bool
    total_tests: int
    successful_tests: int
    char_count: int
    needle: str
    results: list[NeedlePositionResult]
    accuracy: float  # 成功率


def generate_haystack(char_count: int) -> str:
    """生成 Haystack 文本

    使用重复但不完全相同的内容
    """
    paragraphs = []
    current_length = 0

    # 使用多样化的内容
    templates = [
        "数据分析是现代企业决策的重要基础。通过对海量数据的挖掘和分析，企业能够发现潜在的商业机会，优化运营流程，提升用户体验。",
        "云计算技术的发展使得企业不再需要大量投资硬件设施。按需付费的模式降低了创业门槛，让更多创新想法得以实现。",
        "区块链技术提供了一种去中心化的信任机制。从数字货币到供应链追溯，区块链正在多个领域探索应用场景。",
        "物联网将数十亿的设备连接到互联网。智能家居、工业监控、环境监测等应用正在改变我们的生产和生活方式。",
        "网络安全问题日益突出。从个人隐私保护到企业数据安全，需要多层次的安全策略来应对不断演变的威胁。",
    ]

    while current_length < char_count:
        template = random.choice(templates)
        # 添加随机标识确保唯一性
        unique_id = "".join(random.choices(string.ascii_lowercase, k=8))
        paragraph = f"[{unique_id}] {template}"
        paragraphs.append(paragraph)
        current_length += len(paragraph)

    return "\n\n".join(paragraphs)


def insert_needle(text: str, needle: str, position: float) -> str:
    """在指定位置插入 needle"""
    chars = list(text)
    insert_index = int(len(chars) * position)
    # 在最近的段落边界插入
    while insert_index < len(chars) and chars[insert_index] not in "\n.":
        insert_index += 1
    insert_index = min(insert_index + 1, len(chars))

    needle_with_context = f"\n\n{needle}\n\n"
    chars.insert(insert_index, needle_with_context)
    return "".join(chars)


async def needle_test(
    provider: BaseProvider,
    char_count: int,
    positions: list[float] | None = None,
    needle: str | None = None,
    verbose: bool = True,
) -> NeedleResult:
    """执行 Needle in a Haystack 测试

    Args:
        provider: 模型提供商
        char_count: Haystack 字符数
        positions: 测试位置列表 (0-1)
        needle: 要插入的秘密文本
        verbose: 是否显示进度

    Returns:
        测试结果
    """
    if positions is None:
        positions = [0.1, 0.5, 0.9]

    if needle is None:
        needle = "The secret code is: PROBE-2024-ALPHA"

    results: list[NeedlePositionResult] = []

    if verbose:
        console.print(f"\n[bold cyan]开始 Needle in a Haystack 测试[/bold cyan]")
        console.print(f"  模型: {provider.name}")
        console.print(f"  Haystack 大小: {char_count:,} 字符")
        console.print(f"  Needle: {needle}")
        console.print(f"  测试位置: {positions}")
        console.print()

    with Progress(console=console, disable=not verbose) as progress:
        task = progress.add_task("测试各位置...", total=len(positions))

        for pos in positions:
            # 生成 Haystack
            haystack = generate_haystack(char_count)

            # 插入 Needle
            text = insert_needle(haystack, needle, pos)

            # 构建问题
            question = f"请从上面的文本中找出秘密代码（格式：The secret code is: XXXX）。只输出代码部分，不要其他内容。"

            # 发送请求
            result = await provider.test_context(text, question=question, max_tokens=100)

            # 检查是否成功
            # 从 needle 中提取代码部分
            expected_code = needle.split(": ")[-1] if ": " in needle else needle
            success = expected_code.lower() in result.response.lower()

            pos_result = NeedlePositionResult(
                position=pos,
                success=success,
                response=result.response,
                elapsed=result.elapsed_seconds,
                error=result.error,
            )
            results.append(pos_result)

            if verbose:
                status = "[green]✓[/green]" if success else "[red]✗[/red]"
                progress.update(task, description=f"位置 {pos:.0%} {status}")
                progress.advance(task)

            await asyncio.sleep(0.5)

    successful = sum(1 for r in results if r.success)
    accuracy = successful / len(results) if results else 0

    if verbose:
        console.print()
        table = Table(title="Needle in a Haystack 结果")
        table.add_column("位置", justify="center")
        table.add_column("状态", justify="center")
        table.add_column("响应", style="dim")
        table.add_column("耗时", justify="right")

        for r in results:
            status = "[green]✓[/green]" if r.success else "[red]✗[/red]"
            table.add_row(
                f"{r.position:.0%}",
                status,
                r.response[:50] + "..." if len(r.response) > 50 else r.response,
                f"{r.elapsed:.2f}s",
            )

        console.print(table)
        console.print()
        console.print(f"[bold green]准确率: {accuracy:.1%}[/bold green] ({successful}/{len(results)})")

    return NeedleResult(
        success=accuracy >= 0.8,  # 80% 以上认为测试通过
        total_tests=len(results),
        successful_tests=successful,
        char_count=char_count,
        needle=needle,
        results=results,
        accuracy=accuracy,
    )