"""测试检查器模块"""

from unittest.mock import Mock, patch

import pytest
import requests

from bookmark_organizer.models import BookmarkItem
from bookmark_organizer.checker import LinkChecker


class TestLinkChecker:
    """测试LinkChecker类"""

    def test_init(self, sample_bookmarks: list[BookmarkItem]) -> None:
        """测试初始化"""
        checker = LinkChecker(sample_bookmarks)
        assert checker.bookmarks == sample_bookmarks
        assert checker.max_workers == 10
        assert checker.request_timeout == 10

    def test_init_with_custom_params(self, sample_bookmarks: list[BookmarkItem]) -> None:
        """测试使用自定义参数初始化"""
        checker = LinkChecker(
            sample_bookmarks, max_workers=5, request_timeout=20
        )
        assert checker.max_workers == 5
        assert checker.request_timeout == 20

    @pytest.mark.parametrize(
        "status_code,expected_accessible",
        [
            (200, True),
            (301, True),
            (302, True),
            (403, False),
            (404, False),
            (500, False),
        ],
    )
    def test_check_url_head_success(
        self,
        sample_bookmarks: list[BookmarkItem],
        status_code: int,
        expected_accessible: bool,
    ) -> None:
        """测试HEAD请求成功的各种状态码"""
        with patch("requests.head") as mock_head:
            mock_response = Mock()
            mock_response.status_code = status_code
            mock_head.return_value = mock_response

            checker = LinkChecker(sample_bookmarks, request_timeout=5)
            bookmark = sample_bookmarks[0]
            result = checker.check_url(bookmark)

            assert result.is_accessible is expected_accessible
            assert result.status_code == status_code
            mock_head.assert_called_once()

    def test_check_url_head_timeout(self, sample_bookmarks: list[BookmarkItem]) -> None:
        """测试HEAD请求超时"""
        with patch("requests.head") as mock_head:
            mock_head.side_effect = requests.exceptions.Timeout()

            checker = LinkChecker(sample_bookmarks, request_timeout=5)
            bookmark = sample_bookmarks[0]
            result = checker.check_url(bookmark)

            assert result.is_accessible is False
            assert result.status_code == "Timeout"

    def test_check_url_head_error_fallback_to_get(
        self, sample_bookmarks: list[BookmarkItem]
    ) -> None:
        """测试HEAD请求失败时回退到GET请求"""
        with patch("requests.head") as mock_head, patch(
            "requests.get"
        ) as mock_get:
            # HEAD请求抛出异常
            mock_head.side_effect = requests.exceptions.RequestException()

            # GET请求成功
            mock_get_response = Mock()
            mock_get_response.status_code = 200
            mock_get.return_value = mock_get_response

            with patch("bookmark_organizer.checker.BeautifulSoup") as mock_soup:
                mock_soup_instance = Mock()
                mock_soup.return_value = mock_soup_instance
                mock_soup_instance.find.return_value = None
                mock_soup_instance.get_text.return_value = "Test content"

                checker = LinkChecker(sample_bookmarks, request_timeout=5)
                bookmark = sample_bookmarks[0]
                result = checker.check_url(bookmark)

                assert result.is_accessible is True
                assert result.status_code == 200
                mock_head.assert_called_once()
                mock_get.assert_called_once()

    def test_check_url_head_403_fallback_to_get(
        self, sample_bookmarks: list[BookmarkItem]
    ) -> None:
        """测试HEAD返回403时回退到GET请求"""
        with patch("requests.head") as mock_head, patch(
            "requests.get"
        ) as mock_get:
            # HEAD返回403
            mock_head_response = Mock()
            mock_head_response.status_code = 403
            mock_head.return_value = mock_head_response

            # GET返回200
            mock_get_response = Mock()
            mock_get_response.status_code = 200
            mock_get.return_value = mock_get_response

            with patch("bookmark_organizer.checker.BeautifulSoup") as mock_soup:
                mock_soup_instance = Mock()
                mock_soup.return_value = mock_soup_instance
                mock_soup_instance.find.return_value = None
                mock_soup_instance.get_text.return_value = "Test content"

                checker = LinkChecker(sample_bookmarks, request_timeout=5)
                bookmark = sample_bookmarks[0]
                result = checker.check_url(bookmark)

                assert result.is_accessible is True
                assert result.status_code == 200
                mock_head.assert_called_once()
                mock_get.assert_called_once()

    def test_check_url_extract_meta_description(
        self, sample_bookmarks: list[BookmarkItem]
    ) -> None:
        """测试提取meta description"""
        with patch("requests.head") as mock_head:
            # HEAD返回200
            mock_head_response = Mock()
            mock_head_response.status_code = 200
            mock_head.return_value = mock_head_response

            with patch("requests.get") as mock_get:
                mock_get_response = Mock()
                mock_get_response.status_code = 200
                mock_get_response.content = b"<html><head><meta name='description' content='Test description'></head></html>"
                mock_get.return_value = mock_get_response

                checker = LinkChecker(sample_bookmarks, request_timeout=5)
                bookmark = sample_bookmarks[0]
                result = checker.check_url(bookmark)

                assert result.is_accessible is True
                assert result.content_preview == "Test description"

    def test_check_url_extract_text_content(
        self, sample_bookmarks: list[BookmarkItem]
    ) -> None:
        """测试提取文本内容"""
        with patch("requests.head") as mock_head:
            # HEAD返回200，但返回content_preview为空，触发GET
            mock_head_response = Mock()
            mock_head_response.status_code = 200
            mock_head.return_value = mock_head_response

            with patch("requests.get") as mock_get:
                mock_get_response = Mock()
                mock_get_response.status_code = 200
                # 没有meta description的HTML
                mock_get_response.content = b"<html><body>Test text content here</body></html>"
                mock_get.return_value = mock_get_response

                checker = LinkChecker(sample_bookmarks, request_timeout=5)
                bookmark = sample_bookmarks[0]
                result = checker.check_url(bookmark)

                assert result.is_accessible is True
                assert "Test text content here" in result.content_preview

    def test_check_url_content_preview_truncated(
        self, sample_bookmarks: list[BookmarkItem]
    ) -> None:
        """测试内容预览截断到200字符"""
        with patch("requests.head") as mock_head:
            mock_head_response = Mock()
            mock_head_response.status_code = 200
            mock_head.return_value = mock_head_response

            with patch("requests.get") as mock_get:
                mock_get_response = Mock()
                mock_get_response.status_code = 200
                # 超过200字符的内容
                long_content = "a" * 300
                mock_get_response.content = f"<html><head><meta name='description' content='{long_content}'></head></html>".encode()
                mock_get.return_value = mock_get_response

                checker = LinkChecker(sample_bookmarks, request_timeout=5)
                bookmark = sample_bookmarks[0]
                result = checker.check_url(bookmark)

                assert len(result.content_preview) <= 203  # 200 + "..."

    def test_check_url_content_extraction_error(
        self, sample_bookmarks: list[BookmarkItem]
    ) -> None:
        """测试内容提取出错的情况"""
        with patch("requests.head") as mock_head:
            mock_head_response = Mock()
            mock_head_response.status_code = 200
            mock_head.return_value = mock_head_response

            with patch("requests.get") as mock_get:
                mock_get_response = Mock()
                mock_get_response.status_code = 200
                mock_get_response.content = b"invalid html"
                mock_get.return_value = mock_get_response

                # BeautifulSoup抛出异常
                with patch(
                    "bookmark_organizer.checker.BeautifulSoup",
                    side_effect=Exception("Parse error"),
                ):
                    checker = LinkChecker(sample_bookmarks, request_timeout=5)
                    bookmark = sample_bookmarks[0]
                    result = checker.check_url(bookmark)

                    # 内容提取失败不应该影响is_accessible标记
                    assert result.is_accessible is True
                    assert result.content_preview is None

    def test_check_all(self, sample_bookmarks: list[BookmarkItem]) -> None:
        """测试批量检查所有链接"""
        with patch.object(LinkChecker, "check_url") as mock_check:
            # 模拟返回不同结果
            def side_effect(bookmark: BookmarkItem) -> BookmarkItem:
                if "invalid" in bookmark.url:
                    bookmark.is_accessible = False
                    bookmark.status_code = 404
                else:
                    bookmark.is_accessible = True
                    bookmark.status_code = 200
                return bookmark

            mock_check.side_effect = side_effect

            checker = LinkChecker(sample_bookmarks, max_workers=2)
            results = checker.check_all()

            assert len(results) == 3
            assert sum(1 for bm in results if bm.is_accessible) == 2
            assert sum(1 for bm in results if bm.is_accessible is False) == 1

    def test_get_stats(self, sample_bookmarks: list[BookmarkItem]) -> None:
        """测试获取统计信息"""
        # 设置一些书签的状态
        sample_bookmarks[0].is_accessible = True
        sample_bookmarks[0].status_code = 200
        sample_bookmarks[1].is_accessible = False
        sample_bookmarks[1].status_code = 404
        sample_bookmarks[2].is_accessible = True
        sample_bookmarks[2].status_code = 200

        checker = LinkChecker(sample_bookmarks)
        stats = checker.get_stats()

        assert stats.total == 3
        assert stats.accessible == 2
        assert stats.failed == 1
        assert stats.accessible_ratio == 2 / 3
        assert stats.categorized == 0
        assert stats.category_stats == []

    def test_check_all_empty_bookmarks(self) -> None:
        """测试检查空书签列表"""
        checker = LinkChecker([])
        results = checker.check_all()

        assert results == []
