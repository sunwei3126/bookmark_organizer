"""书签解析器模块

负责解析Chrome导出的HTML书签文件。
"""

from typing import Iterator, Optional
from pathlib import Path

from bs4 import BeautifulSoup, Tag

from bookmark_organizer.models import BookmarkItem, ParsedBookmarks


class BookmarkParser:
    """书签解析器

    解析Chrome导出的HTML书签文件，提取所有书签信息。

    Example:
        ```python
        parser = BookmarkParser("bookmarks.html")
        bookmarks = parser.parse()
        for bookmark in bookmarks.bookmarks:
            print(f"{bookmark.title}: {bookmark.url}")
        ```
    """

    def __init__(self, html_file: Path | str) -> None:
        """初始化解析器

        Args:
            html_file: HTML书签文件路径
        """
        self.html_file = Path(html_file)
        self.parsed_bookmarks = ParsedBookmarks()

    def parse(self) -> ParsedBookmarks:
        """解析书签HTML文件

        Returns:
            解析后的书签集合

        Raises:
            FileNotFoundError: 当HTML文件不存在时
            ValueError: 当HTML文件格式错误时
        """
        if not self.html_file.exists():
            raise FileNotFoundError(f"书签文件不存在: {self.html_file}")

        print(f"正在解析书签文件: {self.html_file}")

        try:
            with self.html_file.open("r", encoding="utf-8") as f:
                content = f.read()
        except Exception as exc:
            raise ValueError(f"读取书签文件失败: {exc}") from exc

        soup = BeautifulSoup(content, "html.parser")
        links = self._extract_all_links(soup)

        for link in links:
            bookmark = self._parse_link_tag(link)
            if bookmark:
                self.parsed_bookmarks.add_bookmark(bookmark)

        print(f"共解析到 {self.parsed_bookmarks.total_count} 条书签记录")
        return self.parsed_bookmarks

    def _extract_all_links(self, soup: BeautifulSoup) -> Iterator[Tag]:
        """提取所有的链接标签

        Args:
            soup: BeautifulSoup解析后的HTML对象

        Yields:
            链接标签
        """
        # 查找所有的<a>标签
        for link in soup.find_all("a", href=True):
            href = link.get("href")
            # 只处理http/https链接
            if href and href.startswith(("http://", "https://")):
                yield link

    def _parse_link_tag(self, link: Tag) -> Optional[BookmarkItem]:
        """解析单个链接标签

        Args:
            link: BeautifulSoup的<a>标签对象

        Returns:
            解析后的书签项，解析失败返回None
        """
        try:
            href = link.get("href", "")
            title = link.get_text(strip=True)

            # 跳过空标题或无效链接
            if not title or not href:
                return None

            bookmark = BookmarkItem(
                url=href,
                title=title,
                add_date=link.get("add_date"),
                icon=link.get("icon"),
            )
            return bookmark
        except Exception:
            # 解析失败时跳过该链接
            return None

    def parse_to_list(self) -> list[BookmarkItem]:
        """解析书签并返回列表

        Returns:
            书签项列表

        Note:
            这是parse()方法的简化版本，直接返回列表
        """
        bookmarks = self.parse()
        return bookmarks.bookmarks
