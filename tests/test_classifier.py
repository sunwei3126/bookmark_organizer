"""测试分类器模块"""

from unittest.mock import Mock, patch

import pytest

from bookmark_organizer.models import BookmarkItem
from bookmark_organizer.classifier import AIClassifier


class TestAIClassifier:
    """测试AIClassifier类"""

    def test_init_with_api_key(self) -> None:
        """测试使用API密钥初始化"""
        with patch("bookmark_organizer.classifier.OpenAI") as mock_openai:
            classifier = AIClassifier()
            assert classifier.client is not None
            mock_openai.assert_called_once()

    def test_init_without_api_key(self) -> None:
        """测试不使用API密钥初始化"""
        with patch("bookmark_organizer.classifier.config") as mock_config:
            mock_config.openai_api_key = ""
            classifier = AIClassifier()
            assert classifier.client is None

    def test_simple_classify_programming(self) -> None:
        """测试简单分类：编程技术"""
        classifier = AIClassifier()
        bookmark = BookmarkItem(
            url="https://github.com/python/cpython",
            title="CPython - Python",
        )
        category = classifier._simple_classify(bookmark)
        assert category == "编程技术"

    def test_simple_classify_ai(self) -> None:
        """测试简单分类：AI与机器学习"""
        classifier = AIClassifier()
        bookmark = BookmarkItem(
            url="https://openai.com",
            title="OpenAI - GPT",
        )
        category = classifier._simple_classify(bookmark)
        assert category == "AI与机器学习"

    def test_simple_classify_frontend(self) -> None:
        """测试简单分类：前端开发"""
        classifier = AIClassifier()
        bookmark = BookmarkItem(
            url="https://reactjs.org",
            title="React - JavaScript",
        )
        category = classifier._simple_classify(bookmark)
        assert category == "前端开发"

    def test_simple_classify_unmatched(self) -> None:
        """测试简单分类：未匹配"""
        classifier = AIClassifier()
        bookmark = BookmarkItem(
            url="https://example.com/unknown",
            title="Unknown Site",
        )
        category = classifier._simple_classify(bookmark)
        assert category == "未分类"

    def test_simple_classify_case_insensitive(self) -> None:
        """测试简单分类：大小写不敏感"""
        classifier = AIClassifier()
        bookmark = BookmarkItem(
            url="https://GITHUB.com/python",
            title="PYTHON Repository",
        )
        category = classifier._simple_classify(bookmark)
        assert category == "编程技术"

    def test_simple_classify_url_and_title_matching(self) -> None:
        """测试简单分类：URL或标题匹配"""
        classifier = AIClassifier()
        # URL匹配
        bookmark1 = BookmarkItem(
            url="https://aws.amazon.com",
            title="Amazon",
        )
        # 标题匹配
        bookmark2 = BookmarkItem(
            url="https://example.com",
            title="Docker Tutorial",
        )

        category1 = classifier._simple_classify(bookmark1)
        category2 = classifier._simple_classify(bookmark2)

        assert category1 == "云计算与DevOps"
        assert category2 == "云计算与DevOps"

    def test_classify_batch_without_client(self, sample_bookmarks: list[BookmarkItem]) -> None:
        """测试无AI客户端时的批分类"""
        with patch("bookmark_organizer.classifier.config") as mock_config:
            mock_config.openai_api_key = ""
            classifier = AIClassifier()

            # 为书签设置可访问性
            for bm in sample_bookmarks:
                bm.is_accessible = True

            result = classifier.classify_batch(sample_bookmarks)

            assert all(bm.category for bm in result)
            assert result[0].category == "编程技术"  # GitHub匹配

    def test_classify_batch_with_client_success(
        self, sample_bookmarks: list[BookmarkItem]
    ) -> None:
        """测试有AI客户端时的成功分类"""
        with patch("bookmark_organizer.classifier.OpenAI") as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client

            mock_response = Mock()
            mock_response.choices = [Mock()]
            mock_response.choices[0].message.content = '[{"url": "https://github.com/python/cpython", "category": "编程技术"}]'
            mock_client.chat.completions.create.return_value = mock_response

            classifier = AIClassifier()

            # 为书签设置可访问性
            sample_bookmarks[0].is_accessible = True
            sample_bookmarks[0].url = "https://github.com/python/cpython"

            result = classifier.classify_batch([sample_bookmarks[0]])

            assert result[0].category == "编程技术"

    def test_classify_batch_with_client_error(
        self, sample_bookmarks: list[BookmarkItem]
    ) -> None:
        """测试有AI客户端时的错误分类（回退到简单分类）"""
        with patch("bookmark_organizer.classifier.OpenAI") as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client
            mock_client.chat.completions.create.side_effect = Exception("API Error")

            classifier = AIClassifier()

            # 为书签设置可访问性
            sample_bookmarks[0].is_accessible = True
            sample_bookmarks[0].url = "https://github.com/python/cpython"

            result = classifier.classify_batch([sample_bookmarks[0]])

            # 应该回退到简单分类
            assert result[0].category == "编程技术"

    def test_classify_batch_with_json_in_code_block(
        self, sample_bookmarks: list[BookmarkItem]
    ) -> None:
        """测试AI返回JSON在代码块中的情况"""
        with patch("bookmark_organizer.classifier.OpenAI") as mock_openai:
            mock_client = Mock()
            mock_openai.return_value = mock_client

            mock_response = Mock()
            mock_response.choices = [Mock()]
            # JSON在```json代码块中
            mock_response.choices[0].message.content = """```json
[
  {"url": "https://github.com/python/cpython", "category": "编程技术"}
]
```"""
            mock_client.chat.completions.create.return_value = mock_response

            classifier = AIClassifier()

            sample_bookmarks[0].is_accessible = True
            sample_bookmarks[0].url = "https://github.com/python/cpython"

            result = classifier.classify_batch([sample_bookmarks[0]])

            assert result[0].category == "编程技术"

    def test_classify_all_accessible_only(
        self, sample_bookmarks: list[BookmarkItem]
    ) -> None:
        """测试分类只处理可访问的书签"""
        with patch("bookmark_organizer.classifier.config") as mock_config:
            mock_config.openai_api_key = ""
            mock_config.batch_size = 2

            classifier = AIClassifier()

            # 设置可访问性
            sample_bookmarks[0].is_accessible = True
            sample_bookmarks[1].is_accessible = False  # 不应该被分类
            sample_bookmarks[2].is_accessible = True

            result = classifier.classify_all(sample_bookmarks)

            # 只有可访问的应该被分类
            assert sample_bookmarks[0].category is not None
            assert sample_bookmarks[1].category is None  # 不可访问，保持None
            assert sample_bookmarks[2].category is not None

    def test_classify_all_no_accessible(self, sample_bookmarks: list[BookmarkItem]) -> None:
        """测试没有可访问书签时的分类"""
        with patch("bookmark_organizer.classifier.config") as mock_config:
            mock_config.openai_api_key = ""

            classifier = AIClassifier()

            # 所有书签都不可访问
            for bm in sample_bookmarks:
                bm.is_accessible = False

            result = classifier.classify_all(sample_bookmarks)

            # 没有任何分类变化
            assert all(not bm.category for bm in result)

    def test_get_category_stats(self, sample_bookmarks: list[BookmarkItem]) -> None:
        """测试获取分类统计"""
        classifier = AIClassifier()

        # 设置分类
        sample_bookmarks[0].category = "编程技术"
        sample_bookmarks[1].category = "AI与机器学习"
        sample_bookmarks[2].category = "编程技术"

        stats = classifier.get_category_stats(sample_bookmarks)

        assert stats["编程技术"] == 2
        assert stats["AI与机器学习"] == 1
        assert stats["未分类"] == 0  # 没有未分类的

    def test_get_category_stats_with_unclassified(
        self, sample_bookmarks: list[BookmarkItem]
    ) -> None:
        """测试包含未分类书签的统计"""
        classifier = AIClassifier()

        # 设置分类（有一个未分类）
        sample_bookmarks[0].category = "编程技术"
        sample_bookmarks[1].category = None
        sample_bookmarks[2].category = "AI与机器学习"

        stats = classifier.get_category_stats(sample_bookmarks)

        assert stats["编程技术"] == 1
        assert stats["AI与机器学习"] == 1
        assert stats["未分类"] == 1

    def test_build_classify_prompt(self, sample_bookmarks: list[BookmarkItem]) -> None:
        """测试构建分类提示词"""
        classifier = AIClassifier()

        sample_bookmarks[0].is_accessible = True
        sample_bookmarks[0].content_preview = "Test preview"

        bookmark_data = [
            {
                "url": sample_bookmarks[0].url,
                "title": sample_bookmarks[0].title,
                "preview": "Test preview",
            }
        ]

        prompt = classifier._build_classify_prompt(bookmark_data)

        assert "分类列表" in prompt
        assert "书签列表" in prompt
        assert sample_bookmarks[0].url in prompt
        assert "Test preview" in prompt
        assert "JSON格式返回" in prompt

    def test_parse_classify_result(self) -> None:
        """测试解析分类结果"""
        classifier = AIClassifier()

        result_text = '[{"url": "https://example.com", "category": "技术"}]'
        parsed = classifier._parse_classify_result(result_text)

        assert parsed["https://example.com"] == "技术"

    def test_parse_classify_result_with_code_block(self) -> None:
        """测试解析带代码块的分类结果"""
        classifier = AIClassifier()

        result_text = """```json
[
  {"url": "https://example.com", "category": "技术"}
]
```"""
        parsed = classifier._parse_classify_result(result_text)

        assert parsed["https://example.com"] == "技术"

    def test_parse_classify_result_invalid(self) -> None:
        """测试解析无效的分类结果"""
        classifier = AIClassifier()

        result_text = "invalid json"
        parsed = classifier._parse_classify_result(result_text)

        assert parsed == {}
