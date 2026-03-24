"""报告生成模块"""

from context_probe.report.markdown import generate_markdown_report
from context_probe.report.json_report import generate_json_report

__all__ = ["generate_markdown_report", "generate_json_report"]