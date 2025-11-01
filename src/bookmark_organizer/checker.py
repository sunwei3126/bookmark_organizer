"""链接检查器模块

负责检测书签链接的可访问性和提取内容预览。
"""

import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any

import requests
from bs4 import BeautifulSoup

from bookmark_organizer.config import config
from bookmark_organizer.models import BookmarkItem, ProcessingStats


logger = logging.getLogger(__name__)


class LinkChecker:
    """链接检查器

    批量检测书签链接的可访问性，并尝试提取页面内容预览。

    Attributes:
        bookmarks: 要检查的书签列表
        max_workers: 并发线程数
        request_timeout: 请求超时时间
    """

    def __init__(
        self,
        bookmarks: list[BookmarkItem],
        max_workers: int | None = None,
        request_timeout: int | None = None,
    ) -> None:
        """初始化链接检查器

        Args:
            bookmarks: 要检查的书签列表
            max_workers: 并发线程数，默认为配置值
            request_timeout: 请求超时时间，默认为配置值
        """
        self.bookmarks = bookmarks
        self.max_workers = max_workers or config.max_workers
        self.request_timeout = request_timeout or config.request_timeout

    def check_url(self, bookmark: BookmarkItem) -> BookmarkItem:
        """检查单个URL的可访问性

        使用HEAD请求快速检测，如果需要则使用GET请求获取内容预览。

        Args:
            bookmark: 要检查的书签项

        Returns:
            更新后的书签项（包含检测结果）
        """
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        }

        try:
            # 首先尝试HEAD请求
            response = requests.head(
                bookmark.url,
                timeout=self.request_timeout,
                headers=headers,
                allow_redirects=True,
            )
            bookmark.status_code = response.status_code
            bookmark.is_accessible = response.status_code < 400

            # 对于某些状态码或成功但缺少内容时，尝试GET请求
            if response.status_code in {403, 405, 429} or (
                response.status_code >= 400
            ):
                self._fetch_with_get(bookmark, headers)
            elif bookmark.is_accessible and not bookmark.content_preview:
                self._fetch_with_get(bookmark, headers)

        except requests.exceptions.Timeout:
            bookmark.is_accessible = False
            bookmark.status_code = "Timeout"
            logger.debug("请求超时: %s", bookmark.url)

        except requests.exceptions.RequestException:
            # HEAD请求失败时，尝试GET请求
            self._fetch_with_get(bookmark, headers)

        return bookmark

    def _fetch_with_get(
        self, bookmark: BookmarkItem, headers: dict[str, str]
    ) -> None:
        """使用GET请求获取内容并更新预览

        Args:
            bookmark: 目标书签项
            headers: HTTP请求头
        """
        try:
            response = requests.get(
                bookmark.url,
                timeout=self.request_timeout,
                headers=headers,
                allow_redirects=True,
            )
            bookmark.status_code = response.status_code
            bookmark.is_accessible = response.status_code < 400

            # 如果请求成功，提取内容预览
            if bookmark.is_accessible:
                self._extract_content_preview(bookmark, response.content)

        except requests.exceptions.Timeout:
            bookmark.is_accessible = False
            bookmark.status_code = "Timeout"

        except requests.exceptions.RequestException as exc:
            bookmark.is_accessible = False
            bookmark.status_code = str(type(exc).__name__)
            logger.debug(
                "GET请求失败 %s: %s", bookmark.url, type(exc).__name__
            )

    def _extract_content_preview(
        self, bookmark: BookmarkItem, content: bytes
    ) -> None:
        """提取页面内容预览

        优先使用meta description，否则提取页面文本的前200字符。

        Args:
            bookmark: 目标书签项
            content: 页面HTML内容
        """
        try:
            soup = BeautifulSoup(content, "html.parser")

            # 尝试提取meta description
            meta_desc = soup.find("meta", attrs={"name": "description"})
            if meta_desc and meta_desc.get("content"):
                preview = meta_desc.get("content").strip()
                # 限制长度
                if len(preview) > 200:
                    preview = preview[:200] + "..."
                bookmark.content_preview = preview
                return

            # 如果没有meta description，提取页面文本
            text = soup.get_text()
            # 清理文本
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            preview = " ".join(chunk for chunk in chunks if chunk)

            # 限制长度
            if len(preview) > 200:
                preview = preview[:200] + "..."

            bookmark.content_preview = preview

        except Exception as exc:
            logger.debug("提取内容预览失败 %s: %s", bookmark.url, exc)
            # 提取失败不影响可访问性标记
            bookmark.content_preview = None

    def check_all(self) -> list[BookmarkItem]:
        """批量检测所有链接

        使用多线程并发检测所有书签链接的可访问性。

        Returns:
            检测后的书签列表

        Note:
            会更新每个书签项的is_accessible、status_code和content_preview字段
        """
        total = len(self.bookmarks)

        if total == 0:
            print("提示: 没有需要检测的链接。")
            return self.bookmarks

        print(f"\n开始检测 {total} 个链接的可访问性...")

        checked = 0
        accessible = 0

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # 提交所有任务
            futures = {
                executor.submit(self.check_url, bookmark): bookmark
                for bookmark in self.bookmarks
            }

            # 处理完成的任务
            for future in as_completed(futures):
                bookmark = future.result()
                checked += 1

                if bookmark.is_accessible:
                    accessible += 1

                # 定期输出进度
                if checked % 100 == 0 or checked == total:
                    failures = checked - accessible
                    print(
                        f"进度: {checked}/{total} - 可访问: {accessible} - "
                        f"不可访问: {failures}"
                    )

        # 输出统计信息
        failures = checked - accessible
        success_ratio = accessible / total if total else 0

        print("\n检测完成")
        print(f"总计: {total} 条链接")
        print(f"可访问: {accessible} 条 ({success_ratio*100:.1f}%)")
        print(f"不可访问: {failures} 条")

        return self.bookmarks

    def get_stats(self) -> ProcessingStats:
        """获取检测统计信息

        Returns:
            检测统计信息
        """
        accessible = sum(1 for bm in self.bookmarks if bm.is_accessible)
        failed = sum(1 for bm in self.bookmarks if bm.is_accessible is False)
        total = len(self.bookmarks)

        return ProcessingStats(
            total=total,
            accessible=accessible,
            failed=failed,
            categorized=0,  # 分类统计单独计算
            accessible_ratio=accessible / total if total else 0,
            category_stats=[],  # 分类统计单独计算
        )
