"""JSON 报告生成"""

import json
from datetime import datetime
from pathlib import Path
from typing import Any


def generate_json_report(
    provider_name: str,
    model: str,
    results: dict[str, Any],
    output_path: Path | None = None,
) -> str:
    """生成 JSON 格式的测试报告

    Args:
        provider_name: 提供商名称
        model: 模型名称
        results: 测试结果字典
        output_path: 输出路径（可选）

    Returns:
        JSON 报告内容
    """
    report = {
        "meta": {
            "provider": provider_name,
            "model": model,
            "timestamp": datetime.now().isoformat(),
            "version": "0.1.0",
        },
        "results": results,
    }

    content = json.dumps(report, ensure_ascii=False, indent=2)

    # 保存到文件
    if output_path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(content, encoding="utf-8")

    return content
