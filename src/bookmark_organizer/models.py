"""数据模型模块

定义了书签整理工具中使用的所有数据模型。
"""

from typing import Optional, Union
from pydantic import BaseModel, Field


class BookmarkItem(BaseModel):
    """书签项数据模型

    表示一个Chrome书签条目，包含URL、标题、添加日期等信息。

    Attributes:
        url: 书签的URL地址
        title: 书签的标题
        add_date: 添加日期（时间戳）
        icon: 书签图标URL
        is_accessible: 链接是否可访问（None=未检测, True=可访问, False=不可访问）
        status_code: HTTP状态码或错误信息
        content_preview: 页面内容预览
        category: AI给出的分类
    """

    url: str = Field(..., description="书签的URL地址")
    title: str = Field("", description="书签的标题")
    add_date: Optional[str] = Field(None, description="添加日期（时间戳）")
    icon: Optional[str] = Field(None, description="书签图标URL")
    is_accessible: Optional[bool] = Field(
        None, description="链接是否可访问（None=未检测, True=可访问, False=不可访问）"
    )
    status_code: Optional[Union[int, str]] = Field(
        None, description="HTTP状态码或错误信息"
    )
    content_preview: Optional[str] = Field(
        None, description="页面内容预览（meta description或页面文本前200字符）"
    )
    category: Optional[str] = Field(None, description="AI给出的分类")

    class Config:
        """Pydantic模型配置"""

        arbitrary_types_allowed = True
        populate_by_name = True
        json_schema_extra = {
            "example": {
                "url": "https://example.com",
                "title": "示例网站",
                "add_date": "1234567890",
                "icon": "data:image/png;base64,...",
                "is_accessible": True,
                "status_code": 200,
                "content_preview": "这是一个示例网站...",
                "category": "未分类",
            }
        }

    def __repr__(self) -> str:
        """返回对象的字符串表示"""
        return (
            f"BookmarkItem(url={self.url!r}, title={self.title!r}, "
            f"category={self.category!r}, is_accessible={self.is_accessible})"
        )

    def __str__(self) -> str:
        """返回对象的用户友好字符串表示"""
        return f"{self.title} - {self.url}"


class ParsedBookmarks(BaseModel):
    """解析后的书签集合

    Attributes:
        bookmarks: 书签列表
        total_count: 书签总数
    """

    bookmarks: list[BookmarkItem] = Field(default_factory=list, description="书签列表")
    total_count: int = Field(0, description="书签总数")

    class Config:
        """Pydantic模型配置"""

        arbitrary_types_allowed = True

    def add_bookmark(self, bookmark: BookmarkItem) -> None:
        """添加一个书签

        Args:
            bookmark: 要添加的书签项
        """
        self.bookmarks.append(bookmark)
        self.total_count += 1

    def get_accessible(self) -> list[BookmarkItem]:
        """获取所有可访问的书签

        Returns:
            可访问的书签列表
        """
        return [bm for bm in self.bookmarks if bm.is_accessible]

    def get_by_category(self, category: str) -> list[BookmarkItem]:
        """获取指定分类的书签

        Args:
            category: 分类名称

        Returns:
            该分类下的书签列表
        """
        return [bm for bm in self.bookmarks if bm.category == category]

    def get_failed(self) -> list[BookmarkItem]:
        """获取所有不可访问的书签

        Returns:
            不可访问的书签列表
        """
        return [bm for bm in self.bookmarks if bm.is_accessible is False]


class CacheData(BaseModel):
    """缓存数据模型

    用于存储链接检测和分类的结果缓存。

    Attributes:
        url: 书签URL
        title: 书签标题
        is_accessible: 是否可访问
        status_code: HTTP状态码或错误信息
        content_preview: 内容预览
        category: 分类
    """

    url: str = Field(..., description="书签URL")
    title: str = Field("", description="书签标题")
    is_accessible: Optional[bool] = Field(None, description="是否可访问")
    status_code: Optional[Union[int, str]] = Field(None, description="HTTP状态码或错误信息")
    content_preview: Optional[str] = Field(None, description="内容预览")
    category: Optional[str] = Field(None, description="分类")

    class Config:
        """Pydantic模型配置"""

        arbitrary_types_allowed = True


class CategoryStats(BaseModel):
    """分类统计信息

    Attributes:
        category: 分类名称
        count: 书签数量
        percentage: 占比（百分比）
    """

    category: str = Field(..., description="分类名称")
    count: int = Field(..., description="书签数量")
    percentage: float = Field(..., description="占比（百分比）")

    class Config:
        """Pydantic模型配置"""

        arbitrary_types_allowed = True


class ProcessingStats(BaseModel):
    """处理统计信息

    Attributes:
        total: 总书签数
        accessible: 可访问书签数
        failed: 不可访问书签数
        categorized: 已分类书签数
        accessible_ratio: 可访问率
        category_stats: 分类统计
    """

    total: int = Field(..., description="总书签数")
    accessible: int = Field(..., description="可访问书签数")
    failed: int = Field(..., description="不可访问书签数")
    categorized: int = Field(..., description="已分类书签数")
    accessible_ratio: float = Field(..., description="可访问率")
    category_stats: list[CategoryStats] = Field(
        default_factory=list, description="分类统计"
    )

    class Config:
        """Pydantic模型配置"""

        arbitrary_types_allowed = True
