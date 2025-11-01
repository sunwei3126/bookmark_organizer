"""测试解析器模块"""

import pytest

from bookmark_organizer.models import BookmarkItem
from bookmark_organizer.parser import BookmarkParser


class TestBookmarkParser:
    """测试BookmarkParser类"""

    def test_parse_file_not_found(self, tmp_path: pytest.TempPathFactory) -> None:
        """测试文件不存在的情况"""
        parser = BookmarkParser(tmp_path / "nonexistent.html")
        with pytest.raises(FileNotFoundError):
            parser.parse()

    def test_parse_empty_file(self, tmp_path: pytest.TempPathFactory) -> None:
        """测试空文件的情况"""
        html_file = tmp_path / "empty.html"
        html_file.write_text("", encoding="utf-8")

        parser = BookmarkParser(html_file)
        result = parser.parse()

        assert result.total_count == 0
        assert len(result.bookmarks) == 0

    def test_parse_invalid_html(self, tmp_path: pytest.TempPathFactory) -> None:
        """测试无效HTML的情况"""
        html_file = tmp_path / "invalid.html"
        html_file.write_text("not html", encoding="utf-8")

        parser = BookmarkParser(html_file)
        result = parser.parse()

        assert result.total_count == 0
        assert len(result.bookmarks) == 0

    def test_parse_valid_html(self, temp_html_file: pytest.TempPathFactory) -> None:
        """测试解析有效HTML"""
        parser = BookmarkParser(temp_html_file)
        result = parser.parse()

        assert result.total_count == 4
        assert len(result.bookmarks) == 4

        # 检查书签数据
        bookmarks = result.bookmarks
        assert bookmarks[0].url == "https://github.com/python/cpython"
        assert bookmarks[0].title == "CPython - GitHub"
        assert bookmarks[0].add_date == "1234567890"
        assert bookmarks[0].icon == "data:image/png;base64,..."

        assert bookmarks[1].url == "https://www.openai.com/"
        assert bookmarks[1].title == "OpenAI"
        assert bookmarks[1].add_date == "1234567891"

        assert bookmarks[2].url == "https://example.com/invalid"
        assert bookmarks[2].title == "Invalid Link"
        assert bookmarks[2].add_date == "1234567892"

    def test_parse_skips_invalid_urls(self, tmp_path: pytest.TempPathFactory) -> None:
        """测试跳过无效URL"""
        html_content = """<!DOCTYPE NETSCAPE-Bookmark-file-1>
<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">
<TITLE>Bookmarks</TITLE>
<H1>Bookmarks</H1>
<DL><p>
    <DT><A HREF="javascript:void(0)">JavaScript Link</A>
    <DT><A HREF="mailto:test@example.com">Email Link</A>
    <DT><A HREF="file:///local/file">Local File</A>
    <DT><A HREF="https://valid.com">Valid Link</A>
</DL><p>"""
        html_file = tmp_path / "test.html"
        html_file.write_text(html_content, encoding="utf-8")

        parser = BookmarkParser(html_file)
        result = parser.parse()

        assert result.total_count == 1
        assert result.bookmarks[0].url == "https://valid.com"

    def test_parse_skips_empty_title(self, tmp_path: pytest.TempPathFactory) -> None:
        """测试跳过空标题"""
        html_content = """<!DOCTYPE NETSCAPE-Bookmark-file-1>
<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">
<TITLE>Bookmarks</TITLE>
<H1>Bookmarks</H1>
<DL><p>
    <DT><A HREF="https://example1.com"></A>
    <DT><A HREF="https://example2.com" ADD_DATE="123">Valid Title</A>
</DL><p>"""
        html_file = tmp_path / "test.html"
        html_file.write_text(html_content, encoding="utf-8")

        parser = BookmarkParser(html_file)
        result = parser.parse()

        assert result.total_count == 1
        assert result.bookmarks[0].url == "https://example2.com"

    def test_parse_to_list(self, temp_html_file: pytest.TempPathFactory) -> None:
        """测试parse_to_list方法"""
        parser = BookmarkParser(temp_html_file)
        bookmarks = parser.parse_to_list()

        assert len(bookmarks) == 4
        assert all(isinstance(bm, BookmarkItem) for bm in bookmarks)

    def test_parse_nested_folders(self, tmp_path: pytest.TempPathFactory) -> None:
        """测试解析嵌套文件夹"""
        html_content = """<!DOCTYPE NETSCAPE-Bookmark-file-1>
<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">
<TITLE>Bookmarks</TITLE>
<H1>Bookmarks</H1>
<DL><p>
    <DT><H3 ADD_DATE="123" LAST_MODIFIED="123">Folder1</H3>
    <DL><p>
        <DT><A HREF="https://example1.com">Link1</A>
        <DT><H3 ADD_DATE="124" LAST_MODIFIED="124">Nested Folder</H3>
        <DL><p>
            <DT><A HREF="https://example2.com">Link2</A>
        </DL><p>
    </DL><p>
    <DT><A HREF="https://example3.com">Link3</A>
</DL><p>"""
        html_file = tmp_path / "test.html"
        html_file.write_text(html_content, encoding="utf-8")

        parser = BookmarkParser(html_file)
        result = parser.parse()

        # 应该解析所有链接，不考虑文件夹层级
        assert result.total_count == 3
        assert len(result.bookmarks) == 3

        urls = {bm.url for bm in result.bookmarks}
        assert "https://example1.com" in urls
        assert "https://example2.com" in urls
        assert "https://example3.com" in urls

    def test_parse_special_characters(self, tmp_path: pytest.TempPathFactory) -> None:
        """测试解析特殊字符"""
        html_content = """<!DOCTYPE NETSCAPE-Bookmark-file-1>
<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">
<TITLE>Bookmarks</TITLE>
<H1>Bookmarks</H1>
<DL><p>
    <DT><A HREF="https://example.com/path?param=value&amp;other=123">Link with &amp; chars</A>
</DL><p>"""
        html_file = tmp_path / "test.html"
        html_file.write_text(html_content, encoding="utf-8")

        parser = BookmarkParser(html_file)
        result = parser.parse()

        assert result.total_count == 1
        assert "https://example.com/path?param=value" in result.bookmarks[0].url
        assert "Link with" in result.bookmarks[0].title
