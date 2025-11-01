# Bookmark Organizer

一个用于整理和分类 Chrome 书签的 Python 工具。支持检测链接可访问性、使用 AI 进行智能分类，并生成重新组织的书签文件。

## ✨ 特性

- 🔍 **链接检测**: 批量检测书签链接的可访问性（支持并发）
- 🤖 **AI 智能分类**: 使用 AI API 或关键词规则对书签进行自动分类
- 💾 **缓存支持**: 支持缓存检测结果，提高重复运行效率
- 📊 **详细统计**: 提供分类统计和可访问性报告
- 🛠️ **易于使用**: 支持命令行和 API 两种使用方式
- 🧪 **高质量代码**: 完整类型提示、单元测试和集成测试

## 📦 安装

### 使用 UV (推荐)

```bash
# 克隆仓库
git clone https://github.com/yourusername/bookmark-organizer.git
cd bookmark-organizer

# 安装项目
uv sync
```

### 使用 pip

```bash
# 克隆仓库
git clone https://github.com/yourusername/bookmark-organizer.git
cd bookmark-organizer

# 安装依赖
pip install -e .
```

### 安装开发依赖

```bash
# 安装包含开发依赖的包
uv sync --dev

# 或
pip install -e ".[dev]"
```

## 🚀 快速开始

### 1. 导出 Chrome 书签

1. 打开 Chrome 浏览器
2. 点击右上角三点菜单 → 书签 → 书签管理器
3. 点击右侧「导出书签」
4. 保存为 `bookmarks.html`

### 2. 配置环境变量（可选）

如果你想使用AI智能分类功能，需要配置API密钥：

```bash
# 复制环境变量示例文件
cp .env.example .env

# 编辑 .env 文件，填入你的 OpenAI API 密钥
# 至少需要设置 OPENAI_API_KEY
```

**注意**: 如果不配置API密钥，程序将使用关键词规则进行简单分类。

### 3. 运行书签整理

```bash
# 基本使用
bookmark-organizer --input bookmarks.html --output bookmarks_organized.html

# 使用缓存（加速重复运行）
bookmark-organizer --input bookmarks.html --output bookmarks_organized.html --cache cache.json

# 启用详细输出
bookmark-organizer --input bookmarks.html --verbose
```

### 4. 导入整理后的书签

1. 打开 Chrome 书签管理器
2. 点击「导入书签」
3. 选择生成的文件 `bookmarks_organized.html`

## ⚙️ 配置

### 使用 .env 文件（推荐）

项目支持使用 `.env` 文件管理环境变量，这是在项目中存储配置信息的最佳实践。

```bash
# 1. 复制示例文件
cp .env.example .env

# 2. 编辑 .env 文件，填入你的配置
# 使用你喜欢的编辑器
nano .env
# 或
code .env
```

`.env` 文件包含所有可用的环境变量，并配有详细注释。填写完成后，程序会自动加载这些变量。

### 环境变量

| 变量名 | 描述 | 默认值 |
|--------|------|--------|
| `OPENAI_API_KEY` | OpenAI API 密钥 | - |
| `OPENAI_BASE_URL` | OpenAI API 基础 URL | `https://api.deepseek.com/v1` |
| `AI_MODEL` | AI 模型名称 | `deepseek-chat` |
| `BOOKMARK_ORGANIZER_INPUT` | 默认输入文件路径 | `bookmarks_2025_11_1.html` |
| `BOOKMARK_ORGANIZER_OUTPUT` | 默认输出文件路径 | `bookmarks_reorganized.html` |
| `BOOKMARK_ORGANIZER_CACHE` | 默认缓存文件路径 | `bookmarks_cache.json` |
| `BOOKMARK_ORGANIZER_MAX_WORKERS` | 并发线程数 | `10` |
| `BOOKMARK_ORGANIZER_REQUEST_TIMEOUT` | 请求超时时间（秒） | `10` |
| `BOOKMARK_ORGANIZER_BATCH_SIZE` | AI 分类批处理大小 | `20` |

### 配置文件

创建 `config.yaml` 文件（可选）:

```yaml
# 自定义配置
input: "./bookmarks.html"
output: "./organized.html"
cache: "./cache.json"

# 性能调优
max_workers: 20
request_timeout: 15
batch_size: 50

# AI 配置
ai_model: "deepseek-chat"
```

## 📖 使用指南

### 命令行参数

```bash
$ bookmark-organizer --help

Usage: bookmark-organizer [OPTIONS]

  Chrome书签整理工具

  解析Chrome导出的书签文件，检测链接可访问性，使用AI进行分类，并生成新的书签文件。

Options:
  -i, --input PATH           Chrome 书签 HTML 文件路径
  -o, --output PATH          整理后的 HTML 输出路径
  -c, --cache PATH           链接检测与分类缓存路径
  --max-workers INTEGER      检测链接的线程数
  --request-timeout INTEGER  请求超时时间（秒）
  --batch-size INTEGER       AI分类的批处理数量
  -v, --verbose              启用详细输出
  -s, --silent               启用静默模式
  --no-cache                 忽略缓存，强制重新检测和分类
  --export-cache PATH        导出缓存到指定文件
  --import-cache PATH        从指定文件导入缓存
  --version                  Show the version and exit.
  -h, --help                 Show this message and exit.
```

### API 使用

```python
from pathlib import Path
from bookmark_organizer import (
    BookmarkParser,
    LinkChecker,
    AIClassifier,
    BookmarkGenerator,
)

# 1. 解析书签
parser = BookmarkParser("bookmarks.html")
bookmarks = parser.parse_to_list()

# 2. 检测链接可访问性
checker = LinkChecker(bookmarks, max_workers=10)
bookmarks = checker.check_all()

# 3. AI 分类
classifier = AIClassifier()
bookmarks = classifier.classify_all(bookmarks)

# 4. 生成新书签文件
generator = BookmarkGenerator(bookmarks)
generator.generate_html("organized.html")
```

### 缓存管理

```bash
# 导出缓存
bookmark-organizer --export-cache backup_cache.json

# 导入缓存
bookmark-organizer --import-cache backup_cache.json

# 忽略缓存重新处理
bookmark-organizer --no-cache --input bookmarks.html
```

## 🧪 测试

### 运行测试

```bash
# 运行所有测试
pytest

# 运行测试并生成覆盖率报告
pytest --cov=bookmark_organizer --cov-report=html

# 运行特定测试文件
pytest tests/test_parser.py

# 运行慢速测试
pytest -m slow
```

### 测试覆盖率

```bash
# 查看覆盖率报告
pytest --cov=bookmark_organizer --cov-report=term-missing

# 生成 HTML 覆盖率报告
pytest --cov=bookmark_organizer --cov-report=html:htmlcov
open htmlcov/index.html
```

## 📊 分类系统

### 预定义分类

- 编程技术
- AI 与机器学习
- 数据分析与可视化
- 前端开发
- 后端开发
- 云计算与 DevOps
- 设计与 UI/UX
- 学习资源文档
- 博客与资讯
- 财经与投资
- 效率与工具
- 视频与社交
- 未分类

### 自定义分类

编辑 `src/bookmark_organizer/config.py`:

```python
DEFAULT_CATEGORIES = [
    "你的分类1",
    "你的分类2",
    "你的分类3",
    # ...
]

SIMPLE_CLASSIFY_KEYWORDS = {
    "你的分类1": ["keyword1", "keyword2"],
    "你的分类2": ["keyword3", "keyword4"],
    # ...
}
```

## 🛠️ 开发

### 项目结构

```
bookmark_organizer/
├── src/
│   └── bookmark_organizer/
│       ├── __init__.py          # 包初始化
│       ├── cli.py               # 命令行接口
│       ├── models.py            # 数据模型
│       parser.py                # 解析器
│       checker.py               # 链接检查器
│       classifier.py            # AI 分类器
│       generator.py             # 生成器
│       config.py                # 配置管理
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py              # 测试配置
│   ├── test_models.py           # 模型测试
│   ├── test_parser.py           # 解析器测试
│   ├── test_checker.py          # 检查器测试
│   ├── test_classifier.py       # 分类器测试
│   ├── test_generator.py        # 生成器测试
│   └── test_integration.py      # 集成测试
│
├── docs/                        # 文档
├── .env.example                 # 环境变量示例
├── .env                         # 环境变量（不提交到版本控制）
├── pyproject.toml               # 项目配置
└── README.md                    # 说明文档
```

### 环境配置

开发时建议使用 `.env` 文件管理配置：

```bash
# 1. 复制环境变量示例文件
cp .env.example .env

# 2. 配置你的开发环境变量
# - OPENAI_API_KEY: 你的API密钥
# - 其他配置...

# .env 文件会被自动加载
# 注意：.env 文件已被 .gitignore 忽略，不会提交到版本控制
```

### 代码质量

```bash
# 代码格式化和检查
ruff check .
ruff format .

# 类型检查
mypy src/

# 同时运行所有检查
ruff check . && ruff format . && mypy src/
```

### 预提交钩子

```bash
# 安装 pre-commit
uv sync --dev
pre-commit install

# 手动运行所有钩子
pre-commit run --all-files
```

## 📝 更新日志

### v0.1.0 (2025-11-01)

- ✅ 初始版本发布
- ✅ 支持 Chrome 书签解析
- ✅ 支持链接可访问性检测
- ✅ 支持 AI 智能分类
- ✅ 支持缓存机制
- ✅ 完整的单元测试和集成测试
- ✅ 完整的类型提示和文档

## 🤝 贡献

欢迎贡献！请阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详情。

### 贡献流程

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- [Beautiful Soup](https://www.crummy.com/software/BeautifulSoup/) - HTML 解析
- [Requests](https://requests.readthedocs.io/) - HTTP 库
- [OpenAI](https://openai.com/) - AI 分类支持

## 📞 联系方式

- 项目主页: https://github.com/yourusername/bookmark-organizer
- 问题反馈: https://github.com/yourusername/bookmark-organizer/issues
- 作者邮箱: your.email@example.com

---

⭐ 如果这个项目对你有帮助，请给它一个星标！
