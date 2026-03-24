"""边界测试模块 - 二分查找上下文边界"""

import asyncio
from dataclasses import dataclass

from rich.console import Console
from rich.progress import BarColumn, Progress, TaskProgressColumn, TextColumn, TimeElapsedColumn

from context_probe.providers.base import BaseProvider

console = Console()


@dataclass
class BoundaryResult:
    """边界测试结果"""

    success: bool
    max_chars: int  # 能处理的最大字符数
    max_tokens_estimate: int  # 估算的最大 token 数
    iterations: int  # 二分迭代次数
    details: list[dict]  # 每次迭代的详情


def generate_context_text(char_count: int) -> str:
    """生成指定长度的上下文文本

    使用重复的段落来避免被压缩
    """
    # 使用不同的内容块来避免 tokenization 压缩
    templates = [
        "人工智能技术正在深刻改变我们的生活方式。从智能手机到自动驾驶汽车，从医疗诊断到金融分析，AI的应用越来越广泛。",
        "机器学习是人工智能的核心技术之一。通过大量数据训练，机器学习模型能够识别模式、做出预测，甚至在某些任务上超越人类。",
        "深度学习使用多层神经网络来处理复杂问题。图像识别、语音合成、自然语言处理等领域都取得了突破性进展。",
        "自然语言处理让计算机能够理解和生成人类语言。聊天机器人、机器翻译、文本摘要等应用正在改变我们与信息交互的方式。",
        "计算机视觉技术让机器能够'看见'世界。从人脸识别到医学影像分析，视觉AI正在各行各业发挥重要作用。",
    ]

    paragraphs = []
    current_length = 0

    while current_length < char_count:
        for template in templates:
            paragraph = template
            # 添加唯一标识避免完全重复
            if current_length + len(paragraph) <= char_count:
                paragraphs.append(paragraph)
                current_length += len(paragraph)
            else:
                # 最后一段截断到目标长度
                remaining = char_count - current_length
                if remaining > 0:
                    paragraphs.append(paragraph[:remaining])
                    current_length += remaining
                break

    return "\n\n".join(paragraphs)


async def find_boundary(
    provider: BaseProvider,
    min_chars: int = 10_000,
    max_chars: int = 500_000,
    tolerance: int = 1_000,
    verbose: bool = True,
) -> BoundaryResult:
    """二分查找上下文边界

    Args:
        provider: 模型提供商
        min_chars: 最小字符数
        max_chars: 最大字符数
        tolerance: 容差（字符数）
        verbose: 是否显示进度

    Returns:
        边界测试结果
    """
    details = []
    low, high = min_chars, max_chars
    best_success = 0
    iterations = 0

    if verbose:
        console.print(f"\n[bold cyan]开始边界测试[/bold cyan]")
        console.print(f"  模型: {provider.name}")
        console.print(f"  搜索范围: {min_chars:,} - {max_chars:,} 字符")
        console.print()

    with Progress(
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        TimeElapsedColumn(),
        console=console,
        disable=not verbose,
    ) as progress:
        task = progress.add_task("搜索边界...", total=None)

        while high - low > tolerance:
            iterations += 1
            mid = (low + high) // 2

            # 生成测试文本
            text = generate_context_text(mid)

            # 发送测试请求
            result = await provider.test_context(text)

            detail = {
                "iteration": iterations,
                "chars": mid,
                "success": result.success,
                "elapsed": result.elapsed_seconds,
                "error": result.error,
            }
            details.append(detail)

            if verbose:
                status = "[green]✓[/green]" if result.success else "[red]✗[/red]"
                progress.update(
                    task,
                    description=f"测试 {mid:,} 字符 {status}",
                )

            if result.success:
                best_success = mid
                low = mid
            else:
                high = mid

            # 短暂延迟避免限流
            await asyncio.sleep(0.5)

    # 估算 token 数（假设约 2 字符/token，这是中文的粗略估算）
    estimated_tokens = best_success // 2

    if verbose:
        console.print()
        console.print(f"[bold green]边界测试完成[/bold green]")
        console.print(f"  最大可用上下文: [bold]{best_success:,}[/bold] 字符")
        console.print(f"  估算 token 数: [bold]{estimated_tokens:,}[/bold] tokens")
        console.print(f"  迭代次数: {iterations}")

    return BoundaryResult(
        success=True,
        max_chars=best_success,
        max_tokens_estimate=estimated_tokens,
        iterations=iterations,
        details=details,
    )