"""pytest配置文件

定义测试中使用的公共fixtures。
"""

import sys
from pathlib import Path

# 确保可以导入项目模块（解决IDE中的导入问题）
project_root = Path(__file__).parent.parent
src_path = project_root / "src"
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

from typing import Generator

import pytest

from bookmark_organizer.models import BookmarkItem
from bookmark_organizer.parser import BookmarkParser


@pytest.fixture
def sample_bookmarks() -> list[BookmarkItem]:
    """返回示例书签数据

    Returns:
        示例书签列表
    """
    return [
        BookmarkItem(
            url="https://github.com/python/cpython",
            title="CPython - GitHub",
            add_date="1234567890",
            icon="data:image/png;base64,...",
        ),
        BookmarkItem(
            url="https://www.openai.com/",
            title="OpenAI",
            add_date="1234567891",
        ),
        BookmarkItem(
            url="https://example.com/invalid",
            title="Invalid Link",
            add_date="1234567892",
        ),
    ]


@pytest.fixture
def sample_html_content() -> str:
    """返回示例HTML书签内容

    Returns:
        示例HTML内容
    """
    return """<!DOCTYPE NETSCAPE-Bookmark-file-1>
<!-- This is an automatically generated file.
     It will be read and overwritten.
     DO NOT EDIT! -->
<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">
<TITLE>Bookmarks</TITLE>
<H1>Bookmarks</H1>
<DL><p>
    <DT><H3 ADD_DATE="1234567890" LAST_MODIFIED="1234567890" PERSONAL_TOOLBAR_FOLDER="true">书签栏</H3>
    <DL><p>
        <DT><A HREF="https://github.com/python/cpython" ADD_DATE="1234567890" ICON="data:image/png;base64,...">CPython - GitHub</A>
        <DT><A HREF="https://www.openai.com/" ADD_DATE="1234567891">OpenAI</A>
        <DT><A HREF="https://example.com/invalid" ADD_DATE="1234567892">Invalid Link</A>
        <DT><H3 ADD_DATE="1234567893" LAST_MODIFIED="1234567893">编程技术</H3>
        <DL><p>
            <DT><A HREF="https://stackoverflow.com/" ADD_DATE="1234567894">Stack Overflow</A>
        </DL><p>
    </DL><p>
</DL><p>"""


@pytest.fixture
def temp_html_file(tmp_path: Path, sample_html_content: str) -> Path:
    """创建临时HTML文件

    Args:
        tmp_path: pytest提供的临时路径
        sample_html_content: 示例HTML内容

    Returns:
        临时HTML文件路径
    """
    html_file = tmp_path / "bookmarks.html"
    html_file.write_text(sample_html_content, encoding="utf-8")
    return html_file


@pytest.fixture
def mock_check_response() -> dict:
    """模拟检查响应数据

    Returns:
        模拟响应数据
    """
    return {
        "https://github.com/python/cpython": {
            "is_accessible": True,
            "status_code": 200,
            "content_preview": "The Python programming language",
        },
        "https://www.openai.com/": {
            "is_accessible": True,
            "status_code": 200,
            "content_preview": "AI research company",
        },
        "https://example.com/invalid": {
            "is_accessible": False,
            "status_code": 404,
            "content_preview": None,
        },
    }


@pytest.fixture
def mock_classify_response() -> dict:
    """模拟分类响应数据

    Returns:
        模拟分类响应数据
    """
    return {
        "https://github.com/python/cpython": "编程技术",
        "https://www.openai.com/": "AI与机器学习",
        "https://example.com/invalid": "未分类",
        "https://stackoverflow.com/": "编程技术",
    }
