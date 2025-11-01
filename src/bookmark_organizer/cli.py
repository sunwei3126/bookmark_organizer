"""命令行接口模块

提供命令行工具的入口点和参数解析。
"""

import json
import logging
from pathlib import Path
from typing import Any

import click

from bookmark_organizer.checker import LinkChecker
from bookmark_organizer.classifier import AIClassifier
from bookmark_organizer.config import config
from bookmark_organizer.generator import BookmarkGenerator
from bookmark_organizer.models import CacheData
from bookmark_organizer.parser import BookmarkParser


# 配置日志
logging.basicConfig(
    level=getattr(logging, config.log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)


@click.command(name="bookmark-organizer")
@click.version_option(version="0.1.0", prog_name="bookmark-organizer")
@click.option(
    "--input",
    "-i",
    type=click.Path(path_type=Path),
    default=None,
    help="Chrome 书签 HTML 文件路径",
)
@click.option(
    "--output",
    "-o",
    type=click.Path(path_type=Path),
    default=None,
    help="整理后的 HTML 输出路径",
)
@click.option(
    "--cache",
    "-c",
    type=click.Path(path_type=Path),
    default=None,
    help="链接检测与分类缓存路径",
)
@click.option(
    "--max-workers",
    type=int,
    default=None,
    help="检测链接的线程数",
)
@click.option(
    "--request-timeout",
    type=int,
    default=None,
    help="请求超时时间（秒）",
)
@click.option(
    "--batch-size",
    type=int,
    default=None,
    help="AI分类的批处理数量",
)
@click.option(
    "--verbose",
    "-v",
    is_flag=True,
    help="启用详细输出",
)
@click.option(
    "--silent",
    "-s",
    is_flag=True,
    help="启用静默模式",
)
@click.option(
    "--no-cache",
    is_flag=True,
    help="忽略缓存，强制重新检测和分类",
)
@click.option(
    "--export-cache",
    type=click.Path(path_type=Path),
    help="导出缓存到指定文件",
)
@click.option(
    "--import-cache",
    type=click.Path(path_type=Path),
    help="从指定文件导入缓存",
)
def main(
    input: Path | None,
    output: Path | None,
    cache: Path | None,
    max_workers: int | None,
    request_timeout: int | None,
    batch_size: int | None,
    verbose: bool,
    silent: bool,
    no_cache: bool,
    export_cache: Path | None,
    import_cache: Path | None,
) -> None:
    """Chrome书签整理工具

    解析Chrome导出的书签文件，检测链接可访问性，使用AI进行分类，并生成新的书签文件。
    """
    # 更新配置
    if verbose:
        config.verbose = True
    if silent:
        config.silent = True

    if max_workers:
        config.max_workers = max_workers
    if request_timeout:
        config.request_timeout = request_timeout
    if batch_size:
        config.batch_size = batch_size

    # 处理路径参数
    input_file = input or config.default_input
    output_file = output or config.default_output
    cache_file = cache or config.default_cache

    # 处理缓存导入/导出
    if import_cache:
        _import_cache(import_cache, cache_file)
        return

    if export_cache:
        _export_cache(cache_file, export_cache)
        return

    # 运行主流程
    try:
        run_main_process(input_file, output_file, cache_file, no_cache)
    except KeyboardInterrupt:
        click.echo("\n\n操作被用户中断")
    except Exception as exc:
        logging.exception("执行失败")
        click.echo(f"错误: {exc}", err=True)
        raise click.Abort()


def run_main_process(
    input_file: Path, output_file: Path, cache_file: Path, no_cache: bool
) -> None:
    """运行主处理流程

    Args:
        input_file: 输入文件路径
        output_file: 输出文件路径
        cache_file: 缓存文件路径
        no_cache: 是否忽略缓存
    """
    # 1. 解析书签
    click.echo(f"输入文件: {input_file}")
    parser = BookmarkParser(input_file)
    bookmarks = parser.parse_to_list()

    if not bookmarks:
        click.echo("警告: 未解析到任何书签", err=True)
        return

    # 2. 加载缓存
    cache_data: dict[str, dict[str, Any]] = {}
    reused = 0

    if not no_cache and cache_file.exists():
        click.echo(f"\n检测到缓存文件: {cache_file}")
        if click.confirm("是否使用缓存?", default=True):
            try:
                with cache_file.open("r", encoding="utf-8") as f:
                    cache_list = json.load(f)
                cache_data = {item.get("url", ""): item for item in cache_list}

                for bm in bookmarks:
                    cached = cache_data.get(bm.url)
                    if cached:
                        reused += 1
                        bm.is_accessible = cached.get("is_accessible")
                        bm.status_code = cached.get("status_code")
                        bm.content_preview = cached.get("content_preview")
                        bm.category = cached.get("category")

                click.echo(f"已加载缓存数据: {reused} 条")
            except Exception as exc:
                click.echo(f"加载缓存失败: {exc}", err=True)

    # 3. 检测链接
    need_check = any(bm.is_accessible is None for bm in bookmarks)

    if need_check:
        checker = LinkChecker(bookmarks)
        bookmarks = checker.check_all()

        # 更新缓存
        cache_data.update(
            {
                bm.url: {
                    "url": bm.url,
                    "title": bm.title,
                    "is_accessible": bm.is_accessible,
                    "status_code": bm.status_code,
                    "content_preview": bm.content_preview,
                    "category": bm.category,
                }
                for bm in bookmarks
            }
        )

        # 保存缓存
        cache_file.parent.mkdir(parents=True, exist_ok=True)
        with cache_file.open("w", encoding="utf-8") as f:
            json.dump(list(cache_data.values()), f, ensure_ascii=False, indent=2)
        click.echo(f"\n已保存缓存到: {cache_file}")
    else:
        click.echo("\n所有书签均来自缓存，无需重新检测。")

    # 4. 分类书签
    classifier = AIClassifier()
    bookmarks = classifier.classify_all(bookmarks)

    # 更新缓存中的分类信息
    for bm in bookmarks:
        if bm.url in cache_data:
            cache_data[bm.url]["category"] = bm.category

    # 保存缓存
    cache_file.parent.mkdir(parents=True, exist_ok=True)
    with cache_file.open("w", encoding="utf-8") as f:
        json.dump(list(cache_data.values()), f, ensure_ascii=False, indent=2)

    # 5. 生成书签文件
    generator = BookmarkGenerator(bookmarks)
    generator.generate_html(output_file)

    click.echo(f"\n✅ 完成，生成的书签文件: {output_file}")

    # 6. 显示统计信息
    stats = generator.get_stats()
    click.echo("\n=== 统计信息 ===")
    click.echo(f"总书签数: {stats.total}")
    click.echo(f"可访问: {stats.accessible} ({stats.accessible_ratio*100:.1f}%)")
    click.echo(f"不可访问: {stats.failed}")
    click.echo(f"已分类: {stats.categorized}")

    if stats.category_stats:
        click.echo("\n=== 分类统计 ===")
        for category_stat in stats.category_stats:
            click.echo(
                f"{category_stat.category}: {category_stat.count} 条 "
                f"({category_stat.percentage:.1f}%)"
            )


def _import_cache(source: Path, target: Path) -> None:
    """从文件导入缓存

    Args:
        source: 源缓存文件路径
        target: 目标缓存文件路径
    """
    click.echo(f"从 {source} 导入缓存...")
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
        click.echo(f"缓存已导入到: {target}")
    except Exception as exc:
        click.echo(f"导入缓存失败: {exc}", err=True)
        raise click.Abort()


def _export_cache(source: Path, target: Path) -> None:
    """导出缓存到文件

    Args:
        source: 源缓存文件路径
        target: 目标缓存文件路径
    """
    if not source.exists():
        click.echo(f"源缓存文件不存在: {source}", err=True)
        raise click.Abort()

    click.echo(f"导出缓存从 {source} 到 {target}...")
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
        click.echo(f"缓存已导出到: {target}")
    except Exception as exc:
        click.echo(f"导出缓存失败: {exc}", err=True)
        raise click.Abort()


if __name__ == "__main__":
    main()
