"""Markdown 报告生成"""

from datetime import datetime
from pathlib import Path
from typing import Any


def generate_markdown_report(
    provider_name: str,
    model: str,
    results: dict[str, Any],
    output_path: Path | None = None,
) -> str:
    """生成 Markdown 格式的测试报告

    Args:
        provider_name: 提供商名称
        model: 模型名称
        results: 测试结果字典
        output_path: 输出路径（可选）

    Returns:
        Markdown 报告内容
    """
    lines = [
        f"# Context-Probe 测试报告",
        "",
        f"**提供商**: {provider_name}",
        f"**模型**: {model}",
        f"**测试时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "---",
        "",
    ]

    # 边界测试结果
    if "boundary" in results:
        boundary = results["boundary"]
        lines.extend(
            [
                "## 边界测试",
                "",
                f"- **最大可用上下文**: {boundary.get('max_chars', 0):,} 字符",
                f"- **估算 Token 数**: {boundary.get('max_tokens_estimate', 0):,} tokens",
                f"- **迭代次数**: {boundary.get('iterations', 0)}",
                f"- **测试状态**: {'✓ 成功' if boundary.get('success') else '✗ 失败'}",
                "",
            ]
        )

        # 详细迭代记录
        details = boundary.get("details", [])
        if details:
            lines.extend(
                [
                    "### 迭代详情",
                    "",
                    "| 迭代 | 字符数 | 状态 | 耗时 |",
                    "|------|--------|------|------|",
                ]
            )
            for d in details[-10:]:  # 只显示最后 10 条
                status = "✓" if d.get("success") else "✗"
                lines.append(
                    f"| {d.get('iteration', 0)} | {d.get('chars', 0):,} | {status} | {d.get('elapsed', 0):.2f}s |"
                )
            lines.append("")

    # Needle 测试结果
    if "needle" in results:
        needle = results["needle"]
        lines.extend(
            [
                "## Needle in a Haystack 测试",
                "",
                f"- **Haystack 大小**: {needle.get('char_count', 0):,} 字符",
                f"- **Needle**: `{needle.get('needle', '')}`",
                f"- **准确率**: {needle.get('accuracy', 0):.1%}",
                f"- **测试状态**: {'✓ 成功' if needle.get('success') else '✗ 失败'}",
                "",
            ]
        )

        # 各位置结果
        position_results = needle.get("results", [])
        if position_results:
            lines.extend(
                [
                    "### 各位置结果",
                    "",
                    "| 位置 | 状态 | 响应 | 耗时 |",
                    "|------|------|------|------|",
                ]
            )
            for p in position_results:
                status = "✓" if p.get("success") else "✗"
                response = p.get("response", "")[:30]
                if len(p.get("response", "")) > 30:
                    response += "..."
                lines.append(
                    f"| {p.get('position', 0):.0%} | {status} | {response} | {p.get('elapsed', 0):.2f}s |"
                )
            lines.append("")

    # TPS 测试结果
    if "tps" in results:
        tps = results["tps"]
        lines.extend(
            [
                "## TPS 性能测试",
                "",
                f"- **平均输出 TPS**: {tps.get('avg_tps', 0):.1f} tokens/s",
                f"- **平均吞吐量**: {tps.get('avg_throughput', 0):.1f} tokens/s",
                f"- **测试状态**: {'✓ 成功' if tps.get('success') else '✗ 失败'}",
                "",
            ]
        )

        # 各大小结果
        tps_results = tps.get("results", [])
        if tps_results:
            lines.extend(
                [
                    "### 各大小结果",
                    "",
                    "| 输入大小 | 输入 Tokens | 输出 Tokens | 耗时 | TPS | 状态 |",
                    "|----------|-------------|-------------|------|-----|------|",
                ]
            )
            for r in tps_results:
                status = "✓" if r.get("success") else "✗"
                lines.append(
                    f"| {r.get('char_count', 0):,} | {r.get('input_tokens', 0):,} | "
                    f"{r.get('output_tokens', 0):,} | {r.get('elapsed_seconds', 0):.2f}s | "
                    f"{r.get('tps', 0):.1f} | {status} |"
                )
            lines.append("")

    # 稳定性测试结果
    if "stability" in results:
        stability = results["stability"]
        lines.extend(
            [
                "## 稳定性测试",
                "",
                f"- **测试大小**: {stability.get('char_count', 0):,} 字符",
                f"- **重复次数**: {stability.get('total_runs', 0)}",
                f"- **成功率**: {stability.get('success_rate', 0):.1%}",
                f"- **平均耗时**: {stability.get('avg_elapsed', 0):.2f}s",
                f"- **耗时标准差**: {stability.get('elapsed_stddev', 0):.2f}s",
                f"- **测试状态**: {'✓ 成功' if stability.get('success') else '✗ 失败'}",
                "",
            ]
        )

        # 各次结果
        stability_results = stability.get("results", [])
        if stability_results:
            lines.extend(
                [
                    "### 各次结果",
                    "",
                    "| 序号 | 状态 | 耗时 | 输入 Tokens | 输出 Tokens |",
                    "|------|------|------|-------------|-------------|",
                ]
            )
            for r in stability_results:
                status = "✓" if r.get("success") else "✗"
                lines.append(
                    f"| {r.get('run_index', 0)} | {status} | {r.get('elapsed_seconds', 0):.2f}s | "
                    f"{r.get('input_tokens', 0):,} | {r.get('output_tokens', 0):,} |"
                )
            lines.append("")

    # 总结
    lines.extend(
        [
            "---",
            "",
            "*报告由 Context-Probe 自动生成*",
        ]
    )

    content = "\n".join(lines)

    # 保存到文件
    if output_path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(content, encoding="utf-8")

    return content