"""集成测试

测试完整的书签整理流程。
"""

import json
from pathlib import Path
from unittest.mock import Mock, patch

import pytest

from bookmark_organizer.checker import LinkChecker
from bookmark_organizer.classifier import AIClassifier
from bookmark_organizer.generator import BookmarkGenerator
from bookmark_organizer.models import BookmarkItem
from bookmark_organizer.parser import BookmarkParser


class TestIntegration:
    """集成测试类"""

    def test_full_pipeline_without_ai(self, temp_html_file: Path, tmp_path: Path) -> None:
        """测试完整流程（不使用AI）"""
        # 1. 解析书签
        parser = BookmarkParser(temp_html_file)
        bookmarks = parser.parse_to_list()
        assert len(bookmarks) == 3

        # 2. 设置可访问性（模拟）
        for bm in bookmarks:
            bm.is_accessible = True
            bm.status_code = 200
            bm.content_preview = "Test content"

        # 3. 简单分类
        classifier = AIClassifier()
        with patch("bookmark_organizer.classifier.config") as mock_config:
            mock_config.openai_api_key = ""
            bookmarks = classifier.classify_all(bookmarks)

        # 4. 生成HTML
        output_file = tmp_path / "output.html"
        generator = BookmarkGenerator(bookmarks)
        generator.generate_html(output_file)

        # 验证输出
        assert output_file.exists()
        content = output_file.read_text(encoding="utf-8")
        assert "<!DOCTYPE NETSCAPE-Bookmark-file-1>" in content
        assert "CPython" in content

        stats = generator.get_stats()
        assert stats.total == 3
        assert stats.accessible == 3

    def test_full_pipeline_with_cache(
        self, temp_html_file: Path, tmp_path: Path, mock_check_response: dict
    ) -> None:
        """测试使用缓存的完整流程"""
        # 1. 解析书签
        parser = BookmarkParser(temp_html_file)
        bookmarks = parser.parse_to_list()

        # 2. 模拟检查响应
        for bm in bookmarks:
            if bm.url in mock_check_response:
                response = mock_check_response[bm.url]
                bm.is_accessible = response["is_accessible"]
                bm.status_code = response["status_code"]
                bm.content_preview = response["content_preview"]

        # 3. 分类
        classifier = AIClassifier()
        with patch("bookmark_organizer.classifier.config") as mock_config:
            mock_config.openai_api_key = ""
            bookmarks = classifier.classify_all(bookmarks)

        # 4. 保存缓存
        cache_file = tmp_path / "cache.json"
        cache_data = [
            {
                "url": bm.url,
                "title": bm.title,
                "is_accessible": bm.is_accessible,
                "status_code": bm.status_code,
                "content_preview": bm.content_preview,
                "category": bm.category,
            }
            for bm in bookmarks
        ]
        cache_file.write_text(json.dumps(cache_data, ensure_ascii=False, indent=2))

        # 5. 加载缓存并重新处理
        parser2 = BookmarkParser(temp_html_file)
        bookmarks2 = parser2.parse_to_list()

        # 加载缓存
        with cache_file.open("r", encoding="utf-8") as f:
            cache_list = json.load(f)
        cache_data2 = {item.get("url", ""): item for item in cache_list}

        reused = 0
        for bm in bookmarks2:
            cached = cache_data2.get(bm.url)
            if cached:
                reused += 1
                bm.is_accessible = cached.get("is_accessible")
                bm.status_code = cached.get("status_code")
                bm.content_preview = cached.get("content_preview")
                bm.category = cached.get("category")

        assert reused == 3  # 所有书签都来自缓存

        # 验证缓存的分类结果
        assert bookmarks2[0].category == "编程技术"  # GitHub

    def test_end_to_end_with_mixed_status(
        self, temp_html_file: Path, tmp_path: Path
    ) -> None:
        """测试包含成功和失败书签的端到端流程"""
        # 1. 解析
        parser = BookmarkParser(temp_html_file)
        bookmarks = parser.parse_to_list()

        # 2. 模拟不同状态
        bookmarks[0].is_accessible = True
        bookmarks[0].status_code = 200
        bookmarks[0].category = "编程技术"

        bookmarks[1].is_accessible = True
        bookmarks[1].status_code = 200
        bookmarks[1].category = "AI与机器学习"

        bookmarks[2].is_accessible = False
        bookmarks[2].status_code = 404

        # 3. 生成
        output_file = tmp_path / "output.html"
        generator = BookmarkGenerator(bookmarks)
        generator.generate_html(output_file)

        # 验证
        content = output_file.read_text(encoding="utf-8")

        # 检查分类文件夹
        assert "编程技术" in content
        assert "AI与机器学习" in content
        assert "失败" in content

        # 检查数量显示
        assert "编程技术 (1)" in content
        assert "AI与机器学习 (1)" in content
        assert "失败 (1)" in content

        stats = generator.get_stats()
        assert stats.accessible == 2
        assert stats.failed == 1

    def test_multiple_categories(self, tmp_path: Path) -> None:
        """测试多个分类的情况"""
        # 创建多个书签
        bookmarks = [
            BookmarkItem(url="https://github.com", title="GitHub", category="编程技术"),
            BookmarkItem(url="https://stackoverflow.com", title="Stack Overflow", category="编程技术"),
            BookmarkItem(url="https://openai.com", title="OpenAI", category="AI与机器学习"),
            BookmarkItem(url="https://reactjs.org", title="React", category="前端开发"),
            BookmarkItem(url="https://example.com/invalid", title="Invalid", is_accessible=False),
        ]

        for i, bm in enumerate(bookmarks[:4]):
            bm.is_accessible = True
            bm.status_code = 200

        # 生成
        output_file = tmp_path / "output.html"
        generator = BookmarkGenerator(bookmarks)
        generator.generate_html(output_file)

        # 验证
        content = output_file.read_text(encoding="utf-8")

        # 检查所有分类
        assert "编程技术 (2)" in content
        assert "AI与机器学习 (1)" in content
        assert "前端开发 (1)" in content
        assert "失败 (1)" in content

        # 验证书签在对应分类中
        assert "GitHub" in content
        assert "Stack Overflow" in content
        assert "OpenAI" in content
        assert "React" in content
        assert "Invalid" in content

        stats = generator.get_stats()
        assert len(stats.category_stats) == 4  # 3个分类 + 1个失败

    def test_error_handling_file_write_error(
        self, tmp_path: Path
    ) -> None:
        """测试文件写入错误处理"""
        bookmarks = [
            BookmarkItem(
                url="https://example.com",
                title="Test",
                is_accessible=True,
                category="技术",
            )
        ]

        # 尝试写入到只读目录
        readonly_dir = tmp_path / "readonly"
        readonly_dir.mkdir()
        output_file = readonly_dir / "output.html"

        # 模拟无法写入的情况
        generator = BookmarkGenerator(bookmarks)
        with patch.object(output_file.parent, "mkdir", side_effect=PermissionError()):
            with pytest.raises(ValueError, match="写入书签文件失败"):
                generator.generate_html(output_file)

    def test_parser_with_special_characters(self, tmp_path: Path) -> None:
        """测试解析包含特殊字符的HTML"""
        html_content = """<!DOCTYPE NETSCAPE-Bookmark-file-1>
<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">
<TITLE>Bookmarks</TITLE>
<H1>Bookmarks</H1>
<DL><p>
    <DT><A HREF="https://example.com/test?a=1&amp;b=2&amp;c=3">Test &amp; URL</A>
    <DT><A HREF="https://example.com/html">HTML &lt;tag&gt; test</A>
</DL><p>"""
        html_file = tmp_path / "test.html"
        html_file.write_text(html_content, encoding="utf-8")

        parser = BookmarkParser(html_file)
        bookmarks = parser.parse_to_list()

        assert len(bookmarks) == 2
        # 验证URL中的&被正确处理
        assert "https://example.com/test?a=1" in bookmarks[0].url
        # 验证标题中的特殊字符
        assert "&amp;" in bookmarks[0].title or "&" in bookmarks[0].title

    def test_generator_with_unicode(self, tmp_path: Path) -> None:
        """测试生成包含Unicode字符的HTML"""
        bookmarks = [
            BookmarkItem(
                url="https://example.com",
                title="中文测试 - Chinese Test",
                is_accessible=True,
                category="技术",
            ),
            BookmarkItem(
                url="https://example2.com",
                title="日本語テスト - Japanese",
                is_accessible=True,
                category="技术",
            ),
            BookmarkItem(
                url="https://example3.com",
                title="한국어 - Korean",
                is_accessible=True,
                category="技术",
            ),
        ]

        output_file = tmp_path / "output.html"
        generator = BookmarkGenerator(bookmarks)
        generator.generate_html(output_file)

        content = output_file.read_text(encoding="utf-8")
        assert "中文测试" in content
        assert "日本語テスト" in content
        assert "한국어" in content
