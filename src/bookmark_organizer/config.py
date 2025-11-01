"""配置管理模块

提供统一的配置管理功能，包括默认配置、环境变量支持等。
"""

import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field

# 自动加载 .env 文件
# 查找顺序：当前目录 -> 项目根目录 -> 父目录
load_dotenv()
# 如果在项目根目录，也尝试加载
project_root = Path(__file__).parent.parent.parent
if (project_root / ".env").exists():
    load_dotenv(project_root / ".env")


class AppConfig(BaseModel):
    """应用配置模型

    管理书签整理工具的所有配置选项，支持环境变量覆盖。

    Attributes:
        max_workers: 检测链接的线程数
        request_timeout: 请求超时时间（秒）
        batch_size: AI分类的批处理数量
        base_dir: 基础目录路径
        default_input: 默认输入文件路径
        default_output: 默认输出文件路径
        default_cache: 默认缓存文件路径
        openai_api_key: OpenAI API密钥
        openai_base_url: OpenAI API基础URL
        ai_model: AI模型名称
    """

    max_workers: int = Field(default=10, description="检测链接的线程数")
    request_timeout: int = Field(default=10, description="请求超时时间（秒）")
    batch_size: int = Field(default=20, description="AI分类的批处理数量")

    # 路径配置
    base_dir: Path = Field(
        default_factory=lambda: Path(__file__).parent.parent.parent.parent,
        description="基础目录路径"
    )
    default_input: Path = Field(
        description="默认输入文件路径"
    )
    default_output: Path = Field(
        description="默认输出文件路径"
    )
    default_cache: Path = Field(
        description="默认缓存文件路径"
    )

    # AI配置
    openai_api_key: str = Field(
        default="",
        description="OpenAI API密钥"
    )
    openai_base_url: str = Field(
        default="https://api.deepseek.com/v1",
        description="OpenAI API基础URL"
    )
    ai_model: str = Field(
        default="deepseek-chat",
        description="AI模型名称"
    )

    # 输出控制
    verbose: bool = Field(default=False, description="是否启用详细输出")
    silent: bool = Field(default=False, description="是否启用静默模式")

    class Config:
        """Pydantic模型配置"""

        arbitrary_types_allowed = True
        env_prefix = "BOOKMARK_ORGANIZER_"

    def __init__(self, **data) -> None:
        """初始化配置

        自动计算默认路径（如果未提供）
        """
        # 如果base_dir是默认值，计算默认路径
        if "base_dir" not in data or isinstance(data.get("base_dir"), type(Path())):
            base_dir = Path(__file__).parent.parent.parent.parent

            # 设置默认路径
            data.setdefault("base_dir", base_dir)
            data.setdefault(
                "default_input",
                base_dir / "bookmarks.html"
            )
            data.setdefault(
                "default_output",
                base_dir / "bookmarks_organized.html"
            )
            data.setdefault(
                "default_cache",
                base_dir / "bookmarks_cache.json"
            )

        super().__init__(**data)

        # 从环境变量覆盖配置
        self._load_from_env()

    def _load_from_env(self) -> None:
        """从环境变量加载配置"""
        # AI配置
        if api_key := os.getenv("OPENAI_API_KEY"):
            self.openai_api_key = api_key

        if base_url := os.getenv("OPENAI_BASE_URL"):
            self.openai_base_url = base_url

        if model := os.getenv("AI_MODEL"):
            self.ai_model = model

        # 路径配置
        if input_path := os.getenv("BOOKMARK_ORGANIZER_INPUT"):
            self.default_input = Path(input_path)

        if output_path := os.getenv("BOOKMARK_ORGANIZER_OUTPUT"):
            self.default_output = Path(output_path)

        if cache_path := os.getenv("BOOKMARK_ORGANIZER_CACHE"):
            self.default_cache = Path(cache_path)

        # 性能配置
        if max_workers := os.getenv("BOOKMARK_ORGANIZER_MAX_WORKERS"):
            self.max_workers = int(max_workers)

        if timeout := os.getenv("BOOKMARK_ORGANIZER_REQUEST_TIMEOUT"):
            self.request_timeout = int(timeout)

        if batch_size := os.getenv("BOOKMARK_ORGANIZER_BATCH_SIZE"):
            self.batch_size = int(batch_size)

    @property
    def log_level(self) -> Literal["DEBUG", "INFO", "WARNING", "ERROR"]:
        """获取日志级别"""
        if self.silent:
            return "ERROR"
        if self.verbose:
            return "DEBUG"
        return "INFO"


# 全局配置实例
config = AppConfig()


# 预定义的分类列表
DEFAULT_CATEGORIES = [
    "编程技术",
    "AI与机器学习",
    "数据分析与可视化",
    "前端开发",
    "后端开发",
    "云计算与DevOps",
    "设计与UI/UX",
    "学习资源文档",
    "博客与资讯",
    "财经与投资",
    "效率与工具",
    "视频与社交",
    "未分类",
]

# 简单分类的关键词映射
SIMPLE_CLASSIFY_KEYWORDS = {
    "编程技术": [
        "github",
        "gitlab",
        "npm",
        "pypi",
        "maven",
        "framework",
        "library",
        "stackoverflow",
    ],
    "AI与机器学习": [
        "ai",
        "ml",
        "machine learning",
        "deep learning",
        "neural",
        "openai",
        "claude",
        "gpt",
        "anthropic",
        "huggingface",
        "tensorflow",
        "pytorch",
    ],
    "数据分析与可视化": [
        "data",
        "analytics",
        "visualization",
        "tableau",
        "powerbi",
        "chart",
        "graph",
        "pandas",
        "numpy",
        "matplotlib",
    ],
    "前端开发": [
        "react",
        "vue",
        "angular",
        "javascript",
        "css",
        "html",
        "frontend",
        "ui",
        "typescript",
        "webpack",
        "vite",
    ],
    "后端开发": [
        "backend",
        "api",
        "server",
        "database",
        "sql",
        "postgres",
        "mongodb",
        "redis",
        "django",
        "flask",
        "fastapi",
    ],
    "云计算与DevOps": [
        "aws",
        "azure",
        "gcp",
        "docker",
        "kubernetes",
        "devops",
        "ci/cd",
        "terraform",
        "ansible",
    ],
    "设计与UI/UX": [
        "design",
        "figma",
        "sketch",
        "ui",
        "ux",
        "dribbble",
        "behance",
        "photoshop",
    ],
    "学习资源文档": [
        "docs",
        "documentation",
        "tutorial",
        "learn",
        "course",
        "education",
        "mdn",
        "w3schools",
    ],
    "博客与资讯": [
        "blog",
        "news",
        "medium",
        "article",
        "zhihu",
        "juejin",
        "csdn",
    ],
    "财经与投资": [
        "finance",
        "invest",
        "stock",
        "trading",
        "雪球",
        "投资",
        "joinquant",
        "xueqiu",
        "eastmoney",
        "wind",
    ],
    "效率与工具": [
        "productivity",
        "tool",
        "paywall",
        "notion",
        "obsidian",
        "alfred",
        "1password",
    ],
    "视频与社交": [
        "youtube",
        "twitter",
        "facebook",
        "social",
        "video",
        "bilibili",
        "weibo",
    ],
}
