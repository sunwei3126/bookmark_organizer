"""AI分类器模块

负责使用AI或关键词规则对书签进行分类。
"""

import json
import logging
import re
import time
from typing import Any

import requests
from openai import OpenAI

from bookmark_organizer.config import (
    DEFAULT_CATEGORIES,
    SIMPLE_CLASSIFY_KEYWORDS,
    config,
)
from bookmark_organizer.models import BookmarkItem


logger = logging.getLogger(__name__)


class AIClassifier:
    """AI分类器

    支持使用AI API或简单关键词规则对书签进行分类。

    Example:
        ```python
        classifier = AIClassifier()
        classifier.classify_all(bookmarks)
        ```
    """

    def __init__(self) -> None:
        """初始化AI分类器"""
        api_key = config.openai_api_key
        base_url = config.openai_base_url

        if not api_key:
            logger.warning("未设置OPENAI_API_KEY，将使用关键词规则分类")
            self.client = None
        else:
            try:
                self.client = OpenAI(
                    api_key=api_key,
                    base_url=base_url,
                )
            except Exception as exc:
                logger.warning("初始化OpenAI客户端失败: %s，将使用关键词规则分类", exc)
                self.client = None

        self.categories = DEFAULT_CATEGORIES
        self.batch_size = config.batch_size

    def _simple_classify(self, bookmark: BookmarkItem) -> str:
        """根据URL和标题进行简单分类（不使用AI）

        基于预定义的关键词映射进行分类。

        Args:
            bookmark: 书签项

        Returns:
            分类名称
        """
        url_lower = bookmark.url.lower()
        title_lower = bookmark.title.lower()
        text = f"{url_lower} {title_lower}"

        # 检查每个分类的关键词
        for category, keywords in SIMPLE_CLASSIFY_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text:
                    return category

        return "未分类"

    def classify_batch(self, bookmarks: list[BookmarkItem]) -> list[BookmarkItem]:
        """对一批书签进行分类

        Args:
            bookmarks: 要分类的书签列表

        Returns:
            分类后的书签列表

        Note:
            会更新每个书签项的category字段
        """
        if not bookmarks:
            return bookmarks

        # 如果没有AI客户端，使用简单分类
        if not self.client:
            for bm in bookmarks:
                bm.category = self._simple_classify(bm)
            return bookmarks

        # 准备数据
        bookmark_data = []
        for bm in bookmarks:
            bookmark_data.append(
                {
                    "url": bm.url,
                    "title": bm.title,
                    "preview": bm.content_preview or "",
                }
            )

        # 构建提示词
        prompt = self._build_classify_prompt(bookmark_data)

        try:
            model = config.ai_model
            response = self.client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                temperature=0.3,
                max_tokens=2000,
            )

            result_text = response.choices[0].message.content

            # 解析JSON结果
            url_to_category = self._parse_classify_result(result_text)

            # 应用分类结果
            for bm in bookmarks:
                bm.category = url_to_category.get(bm.url, "未分类")

        except Exception as exc:
            logger.error("AI分类失败: %s", exc)
            # 分类失败时，使用简单分类
            for bm in bookmarks:
                bm.category = self._simple_classify(bm)

        return bookmarks

    def _build_classify_prompt(self, bookmark_data: list[dict[str, Any]]) -> str:
        """构建分类提示词

        Args:
            bookmark_data: 书签数据列表

        Returns:
            格式化的提示词
        """
        return f"""你是一位专业的书签分类助手。请将下面的书签归类到最合适的类别中。

分类列表：
{json.dumps(self.categories, ensure_ascii=False, indent=2)}

书签列表：
{json.dumps(bookmark_data, ensure_ascii=False, indent=2)}

请以JSON格式返回，格式如下：
[
  {{"url": "链接地址", "category": "分类名称"}},
  ...
]

注意：
1. 每个书签只能属于一个类别
2. 综合URL、标题、内容预览做判断
3. 无法确定时使用"未分类"
4. 只返回JSON数组，不要其他解释内容
"""

    def _parse_classify_result(self, result_text: str) -> dict[str, str]:
        """解析分类结果

        从AI返回的文本中提取JSON格式的分类结果。

        Args:
            result_text: AI返回的文本

        Returns:
            URL到分类的映射字典
        """
        # 尝试提取JSON块
        json_match = re.search(r"```json\s*(.*?)\s*```", result_text, re.DOTALL)
        if json_match:
            result_text = json_match.group(1)

        # 尝试直接解析
        try:
            classifications = json.loads(result_text)
            return {item["url"]: item["category"] for item in classifications}
        except Exception as exc:
            logger.debug("解析JSON失败: %s", exc)
            # 尝试提取其他JSON格式
            try:
                json_match = re.search(r"\[.*\]", result_text, re.DOTALL)
                if json_match:
                    classifications = json.loads(json_match.group())
                    return {
                        item["url"]: item["category"]
                        for item in classifications
                    }
            except Exception as exc2:
                logger.debug("二次解析失败: %s", exc2)

        logger.error("无法解析AI分类结果")
        return {}

    def classify_all(self, bookmarks: list[BookmarkItem]) -> list[BookmarkItem]:
        """批量分类所有可访问的书签

        Args:
            bookmarks: 要分类的书签列表

        Returns:
            分类后的书签列表

        Note:
            只对is_accessible为True的书签进行分类
        """
        # 筛选可访问的书签
        accessible_bookmarks = [
            bm for bm in bookmarks if bm.is_accessible
        ]

        print(f"\n开始分类 {len(accessible_bookmarks)} 条可访问的书签...")

        if not accessible_bookmarks:
            print("提示: 没有可供分类的书签。")
            return bookmarks

        total_batches = (len(accessible_bookmarks) - 1) // self.batch_size + 1

        # 分批处理
        for index in range(0, len(accessible_bookmarks), self.batch_size):
            batch = accessible_bookmarks[index : index + self.batch_size]
            batch_num = index // self.batch_size + 1
            print(
                f"处理批次 {batch_num}/{total_batches} "
                f"({len(batch)} 条书签)"
            )

            self.classify_batch(batch)

            # 添加延迟避免API限流
            if self.client and index + self.batch_size < len(accessible_bookmarks):
                time.sleep(1)

        print("分类完成")

        # 统计分类结果
        categorized = sum(
            1 for bm in accessible_bookmarks if bm.category and bm.category != "未分类"
        )
        print(f"已分类: {categorized} 条书签")

        return bookmarks

    def get_category_stats(self, bookmarks: list[BookmarkItem]) -> dict[str, int]:
        """获取分类统计信息

        Args:
            bookmarks: 书签列表

        Returns:
            分类统计字典
        """
        stats = {}
        for bm in bookmarks:
            category = bm.category or "未分类"
            stats[category] = stats.get(category, 0) + 1
        return stats
