"""配置管理模块"""

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


class ProviderConfig(BaseModel):
    """模型提供商配置"""

    name: str
    type: str  # openai, anthropic, ollama
    base_url: str
    api_key: str | None = None
    model: str
    extra: dict[str, Any] = Field(default_factory=dict)


class BoundaryTestConfig(BaseModel):
    """边界测试配置"""

    enabled: bool = True
    min_chars: int = 10_000
    max_chars: int = 500_000
    tolerance: int = 1_000


class NeedleTestConfig(BaseModel):
    """位置检索测试配置"""

    enabled: bool = True
    positions: list[float] = [0.1, 0.5, 0.9]
    needle: str = "The secret code is: PROBE-2024-ALPHA"


class TpsTestConfig(BaseModel):
    """TPS 性能测试配置"""

    enabled: bool = True
    test_sizes: list[int] = [10_000, 50_000, 100_000]


class StabilityTestConfig(BaseModel):
    """稳定性测试配置"""

    enabled: bool = True
    repeat: int = 3


class TestsConfig(BaseModel):
    """测试配置集合"""

    boundary: BoundaryTestConfig = Field(default_factory=BoundaryTestConfig)
    needle: NeedleTestConfig = Field(default_factory=NeedleTestConfig)
    tps: TpsTestConfig = Field(default_factory=TpsTestConfig)
    stability: StabilityTestConfig = Field(default_factory=StabilityTestConfig)


class OutputConfig(BaseModel):
    """输出配置"""

    formats: list[str] = ["terminal", "markdown"]
    output_dir: str = "./reports"


class AppConfig(BaseModel):
    """应用配置"""

    providers: list[ProviderConfig] = Field(default_factory=list)
    tests: TestsConfig = Field(default_factory=TestsConfig)
    output: OutputConfig = Field(default_factory=OutputConfig)


class Settings(BaseSettings):
    """全局设置"""

    database_url: str = "sqlite+aiosqlite:///./context_probe.db"

    model_config = {"env_prefix": "CTX_PROBE_", "env_file": ".env"}


def load_config(config_path: str | Path | None = None) -> AppConfig:
    """加载配置文件"""
    if config_path is None:
        config_path = Path("config.yaml")

    config_path = Path(config_path)
    if not config_path.exists():
        return AppConfig()

    with open(config_path, encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    # 展开环境变量
    data = _expand_env_vars(data)

    return AppConfig(**data)


def _expand_env_vars(data: Any) -> Any:
    """递归展开环境变量"""
    import os
    import re

    if isinstance(data, dict):
        return {k: _expand_env_vars(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [_expand_env_vars(item) for item in data]
    elif isinstance(data, str):
        # 匹配 ${VAR} 或 $VAR 格式
        pattern = r"\$\{([^}]+)\}|\$([A-Za-z_][A-Za-z0-9_]*)"

        def replace(match: re.Match) -> str:
            var_name = match.group(1) or match.group(2)
            return os.environ.get(var_name, match.group(0))

        return re.sub(pattern, replace, data)
    else:
        return data
