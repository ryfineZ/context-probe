"""CLI 入口"""

import asyncio
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from context_probe import __version__
from context_probe.config import AppConfig, load_config
from context_probe.providers import create_provider
from context_probe.providers.base import BaseProvider
from context_probe.report import generate_json_report, generate_markdown_report
from context_probe.storage import Repository

app = typer.Typer(
    name="ctx-probe",
    help="LLM 模型上下文窗口测试工具",
    add_completion=False,
)
console = Console()


def version_callback(value: bool) -> None:
    if value:
        console.print(f"context-probe version {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: Annotated[
        bool,
        typer.Option("--version", "-v", callback=version_callback, help="显示版本信息"),
    ] = False,
) -> None:
    """Context-Probe: LLM 模型上下文窗口测试工具"""
    pass


def create_provider_from_config(provider_config) -> BaseProvider:
    """从配置创建 Provider"""
    return create_provider(
        provider_type=provider_config.type,
        name=provider_config.name,
        base_url=provider_config.base_url,
        model=provider_config.model,
        api_key=provider_config.api_key,
    )


async def run_tests(
    provider: BaseProvider,
    config: AppConfig,
    tests: list[str] | None = None,
    verbose: bool = True,
) -> dict:
    """运行测试"""
    from context_probe.tests import (
        BoundaryResult,
        NeedleResult,
        StabilityResult,
        TpsResult,
        find_boundary,
        needle_test,
        stability_test,
        tps_test,
    )

    results = {}

    # 确定要运行的测试
    if tests is None:
        tests = ["boundary", "needle", "tps", "stability"]

    # 边界测试
    if "boundary" in tests and config.tests.boundary.enabled:
        boundary_result: BoundaryResult = await find_boundary(
            provider=provider,
            min_chars=config.tests.boundary.min_chars,
            max_chars=config.tests.boundary.max_chars,
            tolerance=config.tests.boundary.tolerance,
            verbose=verbose,
        )
        results["boundary"] = {
            "success": boundary_result.success,
            "max_chars": boundary_result.max_chars,
            "max_tokens_estimate": boundary_result.max_tokens_estimate,
            "iterations": boundary_result.iterations,
            "details": boundary_result.details,
        }

    # Needle 测试
    if "needle" in tests and config.tests.needle.enabled:
        # 使用边界测试的结果来确定大小
        char_count = results.get("boundary", {}).get("max_chars", 50000)

        needle_result: NeedleResult = await needle_test(
            provider=provider,
            char_count=min(char_count, 100000),  # 限制最大大小
            positions=config.tests.needle.positions,
            needle=config.tests.needle.needle,
            verbose=verbose,
        )
        results["needle"] = {
            "success": needle_result.success,
            "char_count": needle_result.char_count,
            "needle": needle_result.needle,
            "accuracy": needle_result.accuracy,
            "total_tests": needle_result.total_tests,
            "successful_tests": needle_result.successful_tests,
            "results": [
                {
                    "position": r.position,
                    "success": r.success,
                    "response": r.response,
                    "elapsed": r.elapsed,
                    "error": r.error,
                }
                for r in needle_result.results
            ],
        }

    # TPS 测试
    if "tps" in tests and config.tests.tps.enabled:
        tps_result: TpsResult = await tps_test(
            provider=provider,
            test_sizes=config.tests.tps.test_sizes,
            verbose=verbose,
        )
        results["tps"] = {
            "success": tps_result.success,
            "test_sizes": tps_result.test_sizes,
            "avg_tps": tps_result.avg_tps,
            "avg_throughput": tps_result.avg_throughput,
            "results": [
                {
                    "char_count": r.char_count,
                    "input_tokens": r.input_tokens,
                    "output_tokens": r.output_tokens,
                    "elapsed_seconds": r.elapsed_seconds,
                    "tps": r.tps,
                    "throughput": r.throughput,
                    "success": r.success,
                    "error": r.error,
                }
                for r in tps_result.results
            ],
        }

    # 稳定性测试
    if "stability" in tests and config.tests.stability.enabled:
        char_count = results.get("boundary", {}).get("max_chars", 50000)

        stability_result: StabilityResult = await stability_test(
            provider=provider,
            char_count=min(char_count, 100000),
            repeat=config.tests.stability.repeat,
            verbose=verbose,
        )
        results["stability"] = {
            "success": stability_result.success,
            "total_runs": stability_result.total_runs,
            "successful_runs": stability_result.successful_runs,
            "char_count": stability_result.char_count,
            "success_rate": stability_result.success_rate,
            "avg_elapsed": stability_result.avg_elapsed,
            "elapsed_stddev": stability_result.elapsed_stddev,
            "results": [
                {
                    "run_index": r.run_index,
                    "success": r.success,
                    "elapsed_seconds": r.elapsed_seconds,
                    "input_tokens": r.input_tokens,
                    "output_tokens": r.output_tokens,
                    "response": r.response,
                    "error": r.error,
                }
                for r in stability_result.results
            ],
        }

    return results


@app.command()
def test(
    config_path: Annotated[
        Path | None,
        typer.Option("--config", "-c", help="配置文件路径"),
    ] = None,
    provider_name: Annotated[
        str | None,
        typer.Option("--provider", "-p", help="指定提供商名称"),
    ] = None,
    base_url: Annotated[
        str | None,
        typer.Option("--base-url", "-u", help="API 基础 URL"),
    ] = None,
    api_key: Annotated[
        str | None,
        typer.Option("--api-key", "-k", help="API 密钥"),
    ] = None,
    model: Annotated[
        str | None,
        typer.Option("--model", "-m", help="模型名称"),
    ] = None,
    tests: Annotated[
        str | None,
        typer.Option("--tests", "-t", help="要运行的测试，逗号分隔 (boundary,needle,tps,stability)"),
    ] = None,
    output_formats: Annotated[
        str | None,
        typer.Option("--output", "-o", help="输出格式，逗号分隔 (terminal,markdown,json)"),
    ] = None,
    output_dir: Annotated[
        Path | None,
        typer.Option("--output-dir", "-d", help="输出目录"),
    ] = None,
    save_db: Annotated[
        bool,
        typer.Option("--save-db", help="保存结果到数据库"),
    ] = False,
) -> None:
    """运行测试"""

    # 加载配置
    config = load_config(config_path)

    # 命令行参数覆盖配置
    test_list = tests.split(",") if tests else None
    output_format_list = output_formats.split(",") if output_formats else config.output.formats
    output_directory = output_dir or Path(config.output.output_dir)

    # 确定要测试的提供商
    providers_to_test = []

    if base_url and model:
        # 从命令行参数创建
        providers_to_test.append(
            create_provider(
                provider_type="openai",
                name=model,
                base_url=base_url,
                model=model,
                api_key=api_key,
            )
        )
    elif provider_name:
        # 从配置中查找
        found = False
        for p in config.providers:
            if p.name == provider_name:
                providers_to_test.append(create_provider_from_config(p))
                found = True
                break
        if not found:
            console.print(f"[red]错误: 未找到提供商 '{provider_name}'[/red]")
            raise typer.Exit(1)
    else:
        # 使用所有配置的提供商
        for p in config.providers:
            providers_to_test.append(create_provider_from_config(p))

    if not providers_to_test:
        console.print("[red]错误: 未指定任何提供商[/red]")
        console.print("使用 --base-url 和 --model 或 --config 指定")
        raise typer.Exit(1)

    # 运行测试
    async def run() -> None:
        repository = None
        if save_db:
            repository = Repository()
            await repository.init_db()

        for provider in providers_to_test:
            console.print(
                Panel.fit(
                    f"[bold cyan]测试提供商: {provider.name}[/bold cyan]\n"
                    f"模型: {provider.model}\n"
                    f"URL: {provider.base_url}",
                    title="Context-Probe",
                )
            )

            try:
                async with provider:
                    results = await run_tests(
                        provider=provider,
                        config=config,
                        tests=test_list,
                        verbose=True,
                    )

                # 输出结果
                if "terminal" in output_format_list:
                    # 已经在测试过程中输出了
                    pass

                if "markdown" in output_format_list:
                    md_path = output_directory / f"{provider.name}_{provider.model}.md"
                    generate_markdown_report(
                        provider_name=provider.name,
                        model=provider.model,
                        results=results,
                        output_path=md_path,
                    )
                    console.print(f"\n[green]Markdown 报告已保存: {md_path}[/green]")

                if "json" in output_format_list:
                    json_path = output_directory / f"{provider.name}_{provider.model}.json"
                    generate_json_report(
                        provider_name=provider.name,
                        model=provider.model,
                        results=results,
                        output_path=json_path,
                    )
                    console.print(f"[green]JSON 报告已保存: {json_path}[/green]")

                # 保存到数据库
                if repository:
                    for test_type, result in results.items():
                        await repository.save_test_result(
                            provider_name=provider.name,
                            test_type=test_type,
                            params={},
                            results=result,
                            success=result.get("success", False),
                        )
                    console.print("[green]结果已保存到数据库[/green]")

            except Exception as e:
                console.print(f"[red]测试失败: {e}[/red]")
                raise
            finally:
                if repository:
                    await repository.close()

    asyncio.run(run())


@app.command()
def list_providers(
    config_path: Annotated[
        Path | None,
        typer.Option("--config", "-c", help="配置文件路径"),
    ] = None,
) -> None:
    """列出配置的提供商"""
    config = load_config(config_path)

    if not config.providers:
        console.print("[yellow]未配置任何提供商[/yellow]")
        return

    table = Table(title="已配置的提供商")
    table.add_column("名称")
    table.add_column("类型")
    table.add_column("模型")
    table.add_column("URL")

    for p in config.providers:
        table.add_row(p.name, p.type, p.model, p.base_url)

    console.print(table)


@app.command()
def history(
    provider_name: Annotated[
        str | None,
        typer.Option("--provider", "-p", help="过滤提供商"),
    ] = None,
    test_type: Annotated[
        str | None,
        typer.Option("--type", "-t", help="过滤测试类型"),
    ] = None,
    limit: Annotated[
        int,
        typer.Option("--limit", "-l", help="显示数量"),
    ] = 20,
) -> None:
    """查看测试历史"""

    async def run() -> None:
        repository = Repository()
        await repository.init_db()

        results = await repository.get_test_results(
            provider_name=provider_name,
            test_type=test_type,
            limit=limit,
        )

        if not results:
            console.print("[yellow]无测试记录[/yellow]")
            return

        table = Table(title="测试历史")
        table.add_column("ID")
        table.add_column("提供商")
        table.add_column("测试类型")
        table.add_column("状态")
        table.add_column("时间")

        for r in results:
            status = "[green]✓[/green]" if r.success else "[red]✗[/red]"
            table.add_row(
                str(r.id),
                r.provider_name,
                r.test_type,
                status,
                r.created_at.strftime("%Y-%m-%d %H:%M"),
            )

        console.print(table)
        await repository.close()

    asyncio.run(run())


@app.command()
def web(
    host: Annotated[
        str,
        typer.Option("--host", "-h", help="监听地址"),
    ] = "0.0.0.0",
    port: Annotated[
        int,
        typer.Option("--port", "-p", help="监听端口"),
    ] = 8080,
    reload: Annotated[
        bool,
        typer.Option("--reload", help="开发模式（自动重载）"),
    ] = False,
) -> None:
    """启动 Web UI"""
    import uvicorn

    console.print(f"[bold green]启动 Web UI[/bold green]")
    console.print(f"  API: http://{host}:{port}")
    console.print(f"  文档: http://{host}:{port}/docs")
    console.print()

    uvicorn.run(
        "context_probe.web.app:app",
        host=host,
        port=port,
        reload=reload,
    )


if __name__ == "__main__":
    app()
