"""Bookmark Organizer - Chrome书签整理工具

这个工具可以解析Chrome导出的书签HTML文件，检测链接的可访问性，
使用AI分析内容并重新分类，最后生成新的分类书签HTML文件。

主要功能：
- 解析Chrome导出的HTML书签文件
- 检测链接的可访问性（支持并发检测）
- 使用AI或关键词规则进行智能分类
- 生成重新分类的HTML书签文件
- 支持缓存机制，提高重复运行的效率
"""

__version__ = "0.1.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

from bookmark_organizer.models import (
    BookmarkItem,
    ParsedBookmarks,
    CacheData,
    CategoryStats,
    ProcessingStats,
)
from bookmark_organizer.parser import BookmarkParser
from bookmark_organizer.checker import LinkChecker
from bookmark_organizer.classifier import AIClassifier
from bookmark_organizer.generator import BookmarkGenerator
from bookmark_organizer.config import config, AppConfig

__all__ = [
    "BookmarkItem",
    "ParsedBookmarks",
    "CacheData",
    "CategoryStats",
    "ProcessingStats",
    "BookmarkParser",
    "LinkChecker",
    "AIClassifier",
    "BookmarkGenerator",
    "config",
    "AppConfig",
]
