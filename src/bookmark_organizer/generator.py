"""书签生成器模块

负责生成重新分类后的HTML书签文件。
"""

import html
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

from bookmark_organizer.models import BookmarkItem, CategoryStats, ProcessingStats


class BookmarkGenerator:
    """书签生成器

    生成符合Chrome格式的HTML书签文件，按分类组织书签。

    Example:
        ```python
        generator = BookmarkGenerator(bookmarks)
        generator.generate_html(output_path)
        ```
    """

    def __init__(self, bookmarks: list[BookmarkItem]) -> None:
        """初始化生成器

        Args:
            bookmarks: 要生成的书签列表
        """
        self.bookmarks = bookmarks

    def generate_html(self, output_file: Path | str) -> None:
        """生成新的书签HTML文件

        按分类组织书签，可访问的书签按分类放置，不成功的书签单独放置。

        Args:
            output_file: 输出文件路径

        Raises:
            ValueError: 当输出目录不存在且无法创建时
        """
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        print(f"\n正在生成新的书签文件: {output_path}")

        timestamp = int(time.time())

        # 分类书签
        categorized: defaultdict[str, list[BookmarkItem]] = defaultdict(list)
        failed: list[BookmarkItem] = []

        for bm in self.bookmarks:
            if bm.is_accessible:
                category = bm.category or "未分类"
                categorized[category].append(bm)
            else:
                failed.append(bm)

        # 生成HTML内容
        html_parts = [
            "<!DOCTYPE NETSCAPE-Bookmark-file-1>",
            "<!-- This is an automatically generated file.",
            "     It will be read and overwritten.",
            "     DO NOT EDIT! -->",
            '<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">',
            "<TITLE>Bookmarks</TITLE>",
            "<H1>重新整理的书签</H1>",
            "<DL><p>",
            f'    <DT><H3 ADD_DATE="{timestamp}" LAST_MODIFIED="{timestamp}" PERSONAL_TOOLBAR_FOLDER="true">书签栏</H3>',
            "    <DL><p>",
        ]

        # 添加分类文件夹
        for category in sorted(categorized.keys()):
            bookmarks_in_category = categorized[category]
            html_parts.append(
                f'        <DT><H3 ADD_DATE="{timestamp}" '
                f'LAST_MODIFIED="{timestamp}">{html.escape(category)} '
                f"({len(bookmarks_in_category)})</H3>"
            )
            html_parts.append("        <DL><p>")

            for bm in bookmarks_in_category:
                html_parts.append(self._format_bookmark_item(bm))

            html_parts.append("        </DL><p>")

        # 添加失败的书签文件夹
        if failed:
            html_parts.append(
                f'        <DT><H3 ADD_DATE="{timestamp}" '
                f'LAST_MODIFIED="{timestamp}">失败 ({len(failed)})</H3>'
            )
            html_parts.append("        <DL><p>")
            for bm in failed:
                html_parts.append(self._format_failed_bookmark(bm))
            html_parts.append("        </DL><p>")

        html_parts.extend(["    </DL><p>", "</DL><p>"])

        # 写入文件
        try:
            with output_path.open("w", encoding="utf-8") as f:
                f.write("\n".join(html_parts))
        except Exception as exc:
            raise ValueError(f"写入书签文件失败: {exc}") from exc

        # 输出统计信息
        total_valid = sum(len(bms) for bms in categorized.values())
        total_categories = len(categorized)

        print("\n书签生成完成")
        print(f"有效书签: {total_valid} 条")
        print(f"分类数量: {total_categories} 个")
        if failed:
            print(f"失败书签: {len(failed)} 条，已归档到'失败'文件夹")

    def _format_bookmark_item(self, bookmark: BookmarkItem) -> str:
        """格式化单个书签项

        Args:
            bookmark: 书签项

        Returns:
            格式化的书签HTML
        """
        # 构建属性
        attrs = []

        # 图标
        if bookmark.icon:
            icon_escaped = html.escape(bookmark.icon, quote=True)
            attrs.append(f'ICON="{icon_escaped}"')

        # 添加日期
        if bookmark.add_date:
            add_date_escaped = html.escape(str(bookmark.add_date), quote=True)
            attrs.append(f'ADD_DATE="{add_date_escaped}"')

        # 标题和URL
        title = html.escape(bookmark.title or bookmark.url, quote=True)
        url = html.escape(bookmark.url, quote=True)

        attrs_str = "".join(f" {attr}" for attr in attrs) if attrs else ""

        return f'            <DT><A HREF="{url}"{attrs_str}>{title}</A>'

    def _format_failed_bookmark(self, bookmark: BookmarkItem) -> str:
        """格式化失败的书签项

        在失败书签中添加状态信息。

        Args:
            bookmark: 失败的书签项

        Returns:
            格式化的失败书签HTML
        """
        # 构建属性
        attrs = []

        # 添加日期
        if bookmark.add_date:
            add_date_escaped = html.escape(str(bookmark.add_date), quote=True)
            attrs.append(f'ADD_DATE="{add_date_escaped}"')

        # 标题和URL
        title = html.escape(bookmark.title or bookmark.url, quote=True)
        url = html.escape(bookmark.url, quote=True)
        status = html.escape(str(bookmark.status_code))

        attrs_str = "".join(f" {attr}" for attr in attrs) if attrs else ""

        return (
            f'            <DT><A HREF="{url}"{attrs_str}>'
            f"{title} (状态: {status})</A>"
        )

    def get_stats(self) -> ProcessingStats:
        """获取生成统计信息

        Returns:
            生成统计信息
        """
        accessible = sum(1 for bm in self.bookmarks if bm.is_accessible)
        failed = sum(1 for bm in self.bookmarks if bm.is_accessible is False)
        total = len(self.bookmarks)

        # 计算分类统计
        categorized: defaultdict[str, list[BookmarkItem]] = defaultdict(list)
        for bm in self.bookmarks:
            if bm.is_accessible:
                category = bm.category or "未分类"
                categorized[category].append(bm)

        category_stats = []
        for category, bookmarks_in_category in sorted(categorized.items()):
            count = len(bookmarks_in_category)
            percentage = (count / total * 100) if total > 0 else 0
            category_stats.append(
                CategoryStats(
                    category=category,
                    count=count,
                    percentage=percentage,
                )
            )

        return ProcessingStats(
            total=total,
            accessible=accessible,
            failed=failed,
            categorized=len([bm for bm in self.bookmarks if bm.category]),
            accessible_ratio=accessible / total if total else 0,
            category_stats=category_stats,
        )
