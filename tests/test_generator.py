"""测试生成器模块"""

from pathlib import Path
from unittest.mock import Mock, patch

import pytest

from bookmark_organizer.models import BookmarkItem
from bookmark_organizer.generator import BookmarkGenerator


class TestBookmarkGenerator:
    """测试BookmarkGenerator类"""

    def test_init(self, sample_bookmarks: list[BookmarkItem]) -> None:
        """测试初始化"""
        generator = BookmarkGenerator(sample_bookmarks)
        assert generator.bookmarks == sample_bookmarks

    def test_generate_html_basic(self, tmp_path: Path, sample_bookmarks: list[BookmarkItem]) -> None:
        """测试生成基本HTML"""
        # 设置书签状态和分类
        sample_bookmarks[0].is_accessible = True
        sample_bookmarks[0].category = "编程技术"
        sample_bookmarks[1].is_accessible = True
        sample_bookmarks[1].category = "AI与机器学习"
        sample_bookmarks[2].is_accessible = False

        output_file = tmp_path / "output.html"
        generator = BookmarkGenerator(sample_bookmarks)
        generator.generate_html(output_file)

        # 检查文件是否存在
        assert output_file.exists()

        # 检查内容
        content = output_file.read_text(encoding="utf-8")
        assert "<!DOCTYPE NETSCAPE-Bookmark-file-1>" in content
        assert "<H1>重新整理的书签</H1>" in content
        assert "编程技术" in content
        assert "AI与机器学习" in content
        assert "失败" in content

    def test_generate_html_creates_parent_dir(
        self, tmp_path: Path, sample_bookmarks: list[BookmarkItem]
    ) -> None:
        """测试自动创建父目录"""
        output_dir = tmp_path / "nested" / "dir"
        output_file = output_dir / "output.html"

        sample_bookmarks[0].is_accessible = True
        sample_bookmarks[0].category = "技术"

        generator = BookmarkGenerator(sample_bookmarks)
        generator.generate_html(output_file)

        assert output_file.exists()

    def test_generate_html_with_icon(
        self, tmp_path: Path, sample_bookmarks: list[BookmarkItem]
    ) -> None:
        """测试生成带图标的HTML"""
        sample_bookmarks[0].is_accessible = True
        sample_bookmarks[0].category = "技术"
        sample_bookmarks[0].icon = "data:image/png;base64,test"

        output_file = tmp_path / "output.html"
        generator = BookmarkGenerator(sample_bookmarks)
        generator.generate_html(output_file)

        content = output_file.read_text(encoding="utf-8")
        assert "ICON=" in content

    def test_generate_html_with_add_date(
        self, tmp_path: Path, sample_bookmarks: list[BookmarkItem]
    ) -> None:
        """测试生成带添加日期的HTML"""
        sample_bookmarks[0].is_accessible = True
        sample_bookmarks[0].category = "技术"
        sample_bookmarks[0].add_date = "1234567890"

        output_file = tmp_path / "output.html"
        generator = BookmarkGenerator(sample_bookmarks)
        generator.generate_html(output_file)

        content = output_file.read_text(encoding="utf-8")
        assert "ADD_DATE=" in content

    def test_generate_html_special_characters(
        self, tmp_path: Path, sample_bookmarks: list[BookmarkItem]
    ) -> None:
        """测试生成包含特殊字符的HTML"""
        sample_bookmarks[0].is_accessible = True
        sample_bookmarks[0].category = "技术"
        sample_bookmarks[0].title = "Title with & < > \" characters"
        sample_bookmarks[0].url = "https://example.com/path?param=value&other=123"

        output_file = tmp_path / "output.html"
        generator = BookmarkGenerator(sample_bookmarks)
        generator.generate_html(output_file)

        content = output_file.read_text(encoding="utf-8")
        # 特殊字符应该被转义
        assert "&amp;" in content
        assert "&lt;" in content
        assert "&gt;" in content
        assert "&quot;" in content

    def test_generate_html_no_accessible(
        self, tmp_path: Path, sample_bookmarks: list[BookmarkItem]
    ) -> None:
        """测试所有书签都不可访问时的生成"""
        for bm in sample_bookmarks:
            bm.is_accessible = False

        output_file = tmp_path / "output.html"
        generator = BookmarkGenerator(sample_bookmarks)
        generator.generate_html(output_file)

        content = output_file.read_text(encoding="utf-8")
        # 应该只有失败文件夹
        assert "失败" in content
        assert "CPython" in content  # 失败书签的标题
        assert "OpenAI" in content

    def test_generate_html_all_accessible(
        self, tmp_path: Path, sample_bookmarks: list[BookmarkItem]
    ) -> None:
        """测试所有书签都可访问时的生成"""
        for bm in sample_bookmarks:
            bm.is_accessible = True
            bm.category = "技术"

        output_file = tmp_path / "output.html"
        generator = BookmarkGenerator(sample_bookmarks)
        generator.generate_html(output_file)

        content = output_file.read_text(encoding="utf-8")
        # 不应该有失败文件夹
        assert "失败" not in content

    def test_generate_html_count_in_category(
        self, tmp_path: Path, sample_bookmarks: list[BookmarkItem]
    ) -> None:
        """测试在分类名称中显示书签数量"""
        sample_bookmarks[0].is_accessible = True
        sample_bookmarks[0].category = "技术"
        sample_bookmarks[1].is_accessible = True
        sample_bookmarks[1].category = "技术"
        sample_bookmarks[2].is_accessible = True
        sample_bookmarks[2].category = "AI"

        output_file = tmp_path / "output.html"
        generator = BookmarkGenerator(sample_bookmarks)
        generator.generate_html(output_file)

        content = output_file.read_text(encoding="utf-8")
        # 检查数量显示
        assert "技术 (2)" in content
        assert "AI (1)" in content

    def test_generate_html_failed_bookmark_status(
        self, tmp_path: Path, sample_bookmarks: list[BookmarkItem]
    ) -> None:
        """测试失败书签显示状态信息"""
        sample_bookmarks[0].is_accessible = False
        sample_bookmarks[0].status_code = 404
        sample_bookmarks[1].is_accessible = False
        sample_bookmarks[1].status_code = "Timeout"

        output_file = tmp_path / "output.html"
        generator = BookmarkGenerator(sample_bookmarks)
        generator.generate_html(output_file)

        content = output_file.read_text(encoding="utf-8")
        # 检查状态显示
        assert "(状态: 404)" in content
        assert "(状态: Timeout)" in content

    def test_generate_html_unclassified_category(
        self, tmp_path: Path, sample_bookmarks: list[BookmarkItem]
    ) -> None:
        """测试未分类书签的处理"""
        sample_bookmarks[0].is_accessible = True
        # 不设置category，默认为None
        sample_bookmarks[1].is_accessible = True
        sample_bookmarks[1].category = "未分类"

        output_file = tmp_path / "output.html"
        generator = BookmarkGenerator(sample_bookmarks)
        generator.generate_html(output_file)

        content = output_file.read_text(encoding="utf-8")
        # None会被转换为"未分类"
        assert "未分类" in content

    def test_format_bookmark_item(self, sample_bookmarks: list[BookmarkItem]) -> None:
        """测试格式化书签项"""
        generator = BookmarkGenerator(sample_bookmarks)
        bookmark = sample_bookmarks[0]
        bookmark.icon = "data:image/png;base64,test"
        bookmark.add_date = "1234567890"

        result = generator._format_bookmark_item(bookmark)

        assert bookmark.url in result
        assert bookmark.title in result
        assert "ICON=" in result
        assert "ADD_DATE=" in result

    def test_format_bookmark_item_minimal(self, sample_bookmarks: list[BookmarkItem]) -> None:
        """测试格式化最小书签项"""
        generator = BookmarkGenerator(sample_bookmarks)
        bookmark = BookmarkItem(url="https://example.com", title="Test")

        result = generator._format_bookmark_item(bookmark)

        assert bookmark.url in result
        assert bookmark.title in result
        assert "ICON=" not in result
        assert "ADD_DATE=" not in result

    def test_format_failed_bookmark(self, sample_bookmarks: list[BookmarkItem]) -> None:
        """测试格式化失败书签"""
        generator = BookmarkGenerator(sample_bookmarks)
        bookmark = sample_bookmarks[0]
        bookmark.status_code = 404
        bookmark.add_date = "1234567890"

        result = generator._format_failed_bookmark(bookmark)

        assert bookmark.url in result
        assert bookmark.title in result
        assert "(状态: 404)" in result
        assert "ADD_DATE=" in result

    def test_get_stats(self, sample_bookmarks: list[BookmarkItem]) -> None:
        """测试获取统计信息"""
        sample_bookmarks[0].is_accessible = True
        sample_bookmarks[0].category = "技术"
        sample_bookmarks[1].is_accessible = False
        sample_bookmarks[2].is_accessible = True
        sample_bookmarks[2].category = "AI"

        generator = BookmarkGenerator(sample_bookmarks)
        stats = generator.get_stats()

        assert stats.total == 3
        assert stats.accessible == 2
        assert stats.failed == 1
        assert stats.categorized == 2
        assert len(stats.category_stats) == 2

    def test_get_stats_category_percentages(self, sample_bookmarks: list[BookmarkItem]) -> None:
        """测试统计信息的百分比计算"""
        sample_bookmarks[0].is_accessible = True
        sample_bookmarks[0].category = "技术"
        sample_bookmarks[1].is_accessible = True
        sample_bookmarks[1].category = "技术"
        sample_bookmarks[2].is_accessible = True
        sample_bookmarks[2].category = "AI"

        generator = BookmarkGenerator(sample_bookmarks)
        stats = generator.get_stats()

        # 技术分类占2/3
        tech_stat = next(s for s in stats.category_stats if s.category == "技术")
        assert tech_stat.count == 2
        assert tech_stat.percentage == pytest.approx(66.67, abs=0.01)

    def test_get_stats_no_accessible(self, sample_bookmarks: list[BookmarkItem]) -> None:
        """测试没有可访问书签时的统计"""
        for bm in sample_bookmarks:
            bm.is_accessible = False

        generator = BookmarkGenerator(sample_bookmarks)
        stats = generator.get_stats()

        assert stats.accessible == 0
        assert stats.accessible_ratio == 0
        assert len(stats.category_stats) == 0
