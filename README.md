# Context-Probe

LLM 模型上下文窗口测试工具，帮助验证 API 提供商宣传的上下文窗口大小是否真实。

## 功能

- **边界测试**：二分查找模型能处理的最大上下文
- **位置检索测试**：Needle in a Haystack，测试不同位置的检索能力
- **TPS 性能测试**：测量不同输入大小的吞吐量
- **稳定性测试**：多次重复测试验证稳定性
- **历史结果存储**：SQLite 数据库保存测试历史
- **Web UI**：React 前端 + FastAPI 后端

## 安装

```bash
# 基础安装
pip install -e .

# 包含 Web UI
pip install -e ".[web]"
```

## 快速开始

### CLI 使用

```bash
# 使用命令行参数
ctx-probe test \
  --base-url "https://api.openai.com/v1" \
  --api-key "sk-xxx" \
  --model "gpt-4-turbo" \
  --tests boundary,needle

# 使用配置文件
ctx-probe test --config config.yaml

# 指定提供商
ctx-probe test --config config.yaml --provider "OpenAI GPT-4"

# 保存结果到数据库
ctx-probe test --config config.yaml --save-db

# 导出报告
ctx-probe test --config config.yaml --output markdown,json --output-dir ./reports

# 查看测试历史
ctx-probe history

# 列出配置的提供商
ctx-probe list-providers --config config.yaml
```

### Web UI

```bash
# 启动 Web UI
ctx-probe web

# 开发模式（自动重载）
ctx-probe web --reload

# 指定端口
ctx-probe web --port 3000
```

访问 http://localhost:8080 即可使用 Web UI。

## 配置示例

```yaml
providers:
  - name: "OpenAI GPT-4"
    type: openai
    base_url: "https://api.openai.com/v1"
    api_key: "${OPENAI_API_KEY}"
    model: "gpt-4-turbo"

  - name: "Anthropic Claude"
    type: anthropic
    base_url: "https://api.anthropic.com"
    api_key: "${ANTHROPIC_API_KEY}"
    model: "claude-3-5-sonnet-20241022"

  - name: "本地 Ollama"
    type: ollama
    base_url: "http://localhost:11434"
    model: "llama3"

  - name: "vLLM 服务"
    type: vllm
    base_url: "http://localhost:8000"
    model: "meta-llama/Llama-3-70b"

tests:
  boundary:
    enabled: true
    min_chars: 10000
    max_chars: 500000
    tolerance: 1000

  needle:
    enabled: true
    positions: [0.1, 0.3, 0.5, 0.7, 0.9]
    needle: "The secret code is: PROBE-2024-ALPHA"

  tps:
    enabled: true
    test_sizes: [10000, 50000, 100000]

  stability:
    enabled: true
    repeat: 3

output:
  formats: ["terminal", "markdown", "json"]
  output_dir: "./reports"
```

## 支持的 Provider

| Provider | 类型标识 | 说明 |
|----------|----------|------|
| OpenAI | `openai` | OpenAI 官方 API |
| OpenAI 兼容 | `openai_compatible` | 所有 OpenAI 兼容 API |
| Anthropic | `anthropic` | Claude API |
| Ollama | `ollama` | 本地 Ollama |
| vLLM | `vllm` | vLLM 服务 |

## 项目结构

```
context-probe/
├── pyproject.toml          # 项目配置
├── README.md
├── config.example.yaml     # 配置示例
│
├── context_probe/
│   ├── __init__.py
│   ├── cli.py              # CLI 入口
│   ├── config.py           # 配置管理
│   │
│   ├── providers/          # 模型提供商适配器
│   │   ├── base.py         # 基类
│   │   ├── openai.py       # OpenAI 兼容 API
│   │   ├── anthropic.py    # Claude API
│   │   └── local.py        # Ollama/vLLM
│   │
│   ├── tests/              # 测试模块
│   │   ├── boundary.py     # 边界测试
│   │   ├── needle.py       # 位置检索测试
│   │   ├── tps.py          # TPS 性能测试
│   │   └── stability.py    # 稳定性测试
│   │
│   ├── storage/            # 数据存储
│   │   ├── models.py       # 数据库模型
│   │   └── repository.py   # 数据访问层
│   │
│   ├── web/                # Web UI
│   │   ├── app.py          # FastAPI 应用
│   │   ├── routes.py       # API 路由
│   │   └── frontend/       # React 前端
│   │
│   └── report/             # 报告生成
│       ├── markdown.py     # Markdown 报告
│       └── json_report.py  # JSON 报告
│
└── tests/                  # 单元测试
```

## API 端点

Web UI 提供以下 API：

- `GET /api/providers` - 获取模型列表
- `POST /api/providers` - 添加模型配置
- `POST /api/tests/boundary` - 执行边界测试
- `POST /api/tests/needle` - 执行位置检索测试
- `POST /api/tests/tps` - 执行 TPS 测试
- `POST /api/tests/stability` - 执行稳定性测试
- `GET /api/reports` - 获取报告列表
- `GET /api/reports/{id}` - 获取单个报告
- `DELETE /api/reports/{id}` - 删除报告
- `WebSocket /api/ws/test` - 实时测试进度

## 开发

```bash
# 安装开发依赖
pip install -e ".[dev,web]"

# 运行测试
pytest

# 代码格式化
ruff format .

# 类型检查
mypy context_probe
```

## License

MIT
