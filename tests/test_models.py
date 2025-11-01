"""测试数据模型模块"""

import pytest

from bookmark_organizer.models import (
    BookmarkItem,
    ParsedBookmarks,
    CacheData,
    CategoryStats,
    ProcessingStats,
)


class TestBookmarkItem:
    """测试BookmarkItem模型"""

    def test_init_basic(self) -> None:
        """测试基本初始化"""
        bookmark = BookmarkItem(url="https://example.com", title="Example")
        assert bookmark.url == "https://example.com"
        assert bookmark.title == "Example"
        assert bookmark.is_accessible is None
        assert bookmark.category is None

    def test_init_with_all_fields(self) -> None:
        """测试带所有字段的初始化"""
        bookmark = BookmarkItem(
            url="https://example.com",
            title="Example",
            add_date="1234567890",
            icon="data:image/png;base64,...",
            is_accessible=True,
            status_code=200,
            content_preview="Example page",
            category="技术",
        )
        assert bookmark.url == "https://example.com"
        assert bookmark.title == "Example"
        assert bookmark.add_date == "1234567890"
        assert bookmark.icon == "data:image/png;base64,..."
        assert bookmark.is_accessible is True
        assert bookmark.status_code == 200
        assert bookmark.content_preview == "Example page"
        assert bookmark.category == "技术"

    def test_repr(self) -> None:
        """测试__repr__方法"""
        bookmark = BookmarkItem(
            url="https://example.com", title="Example", category="技术", is_accessible=True
        )
        result = repr(bookmark)
        assert "https://example.com" in result
        assert "Example" in result
        assert "技术" in result
        assert "True" in result

    def test_str(self) -> None:
        """测试__str__方法"""
        bookmark = BookmarkItem(url="https://example.com", title="Example")
        result = str(bookmark)
        assert result == "Example - https://example.com"


class TestParsedBookmarks:
    """测试ParsedBookmarks模型"""

    def test_init(self) -> None:
        """测试初始化"""
        parsed = ParsedBookmarks()
        assert parsed.bookmarks == []
        assert parsed.total_count == 0

    def test_add_bookmark(self) -> None:
        """测试添加书签"""
        parsed = ParsedBookmarks()
        bookmark = BookmarkItem(url="https://example.com", title="Example")

        parsed.add_bookmark(bookmark)

        assert len(parsed.bookmarks) == 1
        assert parsed.total_count == 1
        assert parsed.bookmarks[0] == bookmark

    def test_get_accessible(self) -> None:
        """测试获取可访问书签"""
        parsed = ParsedBookmarks()
        parsed.add_bookmark(
            BookmarkItem(url="https://example1.com", title="1", is_accessible=True)
        )
        parsed.add_bookmark(
            BookmarkItem(url="https://example2.com", title="2", is_accessible=False)
        )
        parsed.add_bookmark(
            BookmarkItem(url="https://example3.com", title="3", is_accessible=True)
        )

        accessible = parsed.get_accessible()
        assert len(accessible) == 2
        assert accessible[0].title == "1"
        assert accessible[1].title == "3"

    def test_get_by_category(self) -> None:
        """测试按分类获取书签"""
        parsed = ParsedBookmarks()
        parsed.add_bookmark(
            BookmarkItem(url="https://example1.com", title="1", category="技术")
        )
        parsed.add_bookmark(
            BookmarkItem(url="https://example2.com", title="2", category="设计")
        )
        parsed.add_bookmark(
            BookmarkItem(url="https://example3.com", title="3", category="技术")
        )

        tech = parsed.get_by_category("技术")
        assert len(tech) == 2
        assert tech[0].title == "1"
        assert tech[1].title == "3"

    def test_get_failed(self) -> None:
        """测试获取失败的书签"""
        parsed = ParsedBookmarks()
        parsed.add_bookmark(
            BookmarkItem(url="https://example1.com", title="1", is_accessible=True)
        )
        parsed.add_bookmark(
            BookmarkItem(url="https://example2.com", title="2", is_accessible=False)
        )
        parsed.add_bookmark(
            BookmarkItem(url="https://example3.com", title="3", is_accessible=False)
        )

        failed = parsed.get_failed()
        assert len(failed) == 2
        assert failed[0].title == "2"
        assert failed[1].title == "3"


class TestCacheData:
    """测试CacheData模型"""

    def test_init(self) -> None:
        """测试初始化"""
        cache = CacheData(url="https://example.com")
        assert cache.url == "https://example.com"
        assert cache.title == ""

    def test_init_with_all_fields(self) -> None:
        """测试带所有字段的初始化"""
        cache = CacheData(
            url="https://example.com",
            title="Example",
            is_accessible=True,
            status_code=200,
            content_preview="Example page",
            category="技术",
        )
        assert cache.url == "https://example.com"
        assert cache.title == "Example"
        assert cache.is_accessible is True
        assert cache.status_code == 200
        assert cache.content_preview == "Example page"
        assert cache.category == "技术"


class TestCategoryStats:
    """测试CategoryStats模型"""

    def test_init(self) -> None:
        """测试初始化"""
        stats = CategoryStats(category="技术", count=10, percentage=50.0)
        assert stats.category == "技术"
        assert stats.count == 10
        assert stats.percentage == 50.0


class TestProcessingStats:
    """测试ProcessingStats模型"""

    def test_init(self) -> None:
        """测试初始化"""
        stats = ProcessingStats(
            total=100,
            accessible=80,
            failed=20,
            categorized=70,
            accessible_ratio=0.8,
        )
        assert stats.total == 100
        assert stats.accessible == 80
        assert stats.failed == 20
        assert stats.categorized == 70
        assert stats.accessible_ratio == 0.8
        assert stats.category_stats == []

    def test_init_with_category_stats(self) -> None:
        """测试带分类统计的初始化"""
        category_stats = [
            CategoryStats(category="技术", count=50, percentage=50.0),
            CategoryStats(category="设计", count=30, percentage=30.0),
        ]
        stats = ProcessingStats(
            total=100,
            accessible=80,
            failed=20,
            categorized=80,
            accessible_ratio=0.8,
            category_stats=category_stats,
        )
        assert len(stats.category_stats) == 2
        assert stats.category_stats[0].category == "技术"
        assert stats.category_stats[1].category == "设计"
