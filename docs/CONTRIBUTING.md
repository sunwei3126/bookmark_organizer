# 贡献指南

首先，非常感谢您对本项目的兴趣！我们欢迎所有形式的贡献，无论是 bug 报告、功能请求、文档改进还是代码贡献。

## 目录

- [行为准则](#行为准则)
- [如何贡献](#如何贡献)
- [开发环境设置](#开发环境设置)
- [开发流程](#开发流程)
- [代码规范](#代码规范)
- [测试指南](#测试指南)
- [提交指南](#提交指南)

## 行为准则

请阅读并遵守我们的[行为准则](CODE_OF_CONDUCT.md)。我们致力于营造一个友好、包容的社区环境。

## 如何贡献

### 报告 Bug

如果您发现了 bug，请创建一个 Issue 并包含以下信息：

- **bug 的简要描述**
- **重现步骤**（详细的步骤说明）
- **预期行为**
- **实际行为**
- **截图**（如果适用）
- **环境信息**（Python 版本、操作系统等）

### 提议功能

我们欢迎新功能的提议！请创建一个 Issue 并描述：

- **您希望的功能**
- **该功能解决的问题**
- **您对该功能实现的建议**

### 提交代码

1. Fork 这个仓库
2. 创建您的特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交您的更改 (`git commit -m 'Add some amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 开启一个 Pull Request

## 开发环境设置

### 前提条件

- Python 3.9 或更高版本
- UV 包管理器（推荐）或 pip

### 步骤

1. Fork 本仓库

2. 克隆您的 Fork

```bash
git clone https://github.com/your-username/bookmark-organizer.git
cd bookmark-organizer
```

3. 创建虚拟环境

```bash
# 使用 UV
uv venv
source .venv/bin/activate  # Linux/Mac
# 或
.venv\Scripts\activate  # Windows

# 或使用 pip
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
```

4. 安装依赖

```bash
# 使用 UV
uv sync --dev

# 或使用 pip
pip install -e ".[dev]"
```

5. 安装 pre-commit 钩子

```bash
pre-commit install
```

6. 验证安装

```bash
pytest
```

## 开发流程

### 1. 创建分支

```bash
git checkout -b feature/your-feature-name
# 或
git checkout -b fix/bug-description
```

### 2. 开发

- 遵循[代码规范](#代码规范)
- 添加适当的测试
- 更新文档（如有必要）

### 3. 运行检查

```bash
# 运行测试
pytest

# 代码格式化和检查
ruff check .
ruff format .

# 类型检查
mypy src/

# 安全检查
bandit -r src/
```

### 4. 提交更改

```bash
git add .
git commit -m "feat: add awesome feature"
```

### 5. 推送并创建 PR

```bash
git push origin feature/your-feature-name
```

然后在 GitHub 上创建 Pull Request。

## 代码规范

### Python 风格指南

我们使用以下工具来确保代码质量：

- **Ruff**: 代码格式化和 linting
- **MyPy**: 类型检查
- **Black**: 代码格式化（通过 Ruff）

### 类型提示

所有代码都应该包含类型提示：

```python
from typing import List, Optional

def process_bookmarks(
    bookmarks: List[BookmarkItem],
    max_workers: Optional[int] = None,
) -> List[ProcessedBookmark]:
    """Process bookmarks with optional parallelization."""
    pass
```

### 文档字符串

使用 Google 风格的文档字符串：

```python
def parse_html(html_content: str) -> list[BookmarkItem]:
    """Parse HTML content and extract bookmark items.

    Args:
        html_content: The HTML content to parse.

    Returns:
        A list of parsed BookmarkItem objects.

    Raises:
        ValueError: If the HTML content is invalid.
    """
    pass
```

### 异常处理

- 使用特定的异常类型
- 提供清晰的错误消息
- 记录日志（使用 `logging` 模块）

```python
import logging

logger = logging.getLogger(__name__)

try:
    result = risky_operation()
except SpecificError as exc:
    logger.error("Operation failed: %s", exc)
    raise
```

## 测试指南

### 编写测试

- 为新功能编写测试
- 为 bug 修复编写回归测试
- 使用描述性的测试名称

```python
def test_classifier_with_ai_api_success(mock_openai_client):
    """Test successful classification using AI API."""
    classifier = AIClassifier()
    bookmarks = [BookmarkItem(url="https://example.com", title="Test")]
    bookmarks[0].is_accessible = True

    result = classifier.classify_all(bookmarks)

    assert result[0].category == "Expected Category"
```

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_parser.py

# 运行测试并生成覆盖率报告
pytest --cov=bookmark_organizer --cov-report=html

# 跳过慢速测试
pytest -m "not slow"

# 运行集成测试
pytest -m integration
```

### 测试覆盖率

- 目标：80% 以上的代码覆盖率
- 关键功能：90% 以上的覆盖率
- 使用 `pytest --cov` 生成报告

## 提交指南

### 提交消息格式

使用 [Conventional Commits](https://www.conventionalcommits.org/) 格式：

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

### 类型 (type)

- `feat`: 新功能
- `fix`: bug 修复
- `docs`: 文档更改
- `style`: 代码格式（不影响功能）
- `refactor`: 代码重构
- `test`: 添加或修改测试
- `chore`: 构建过程或辅助工具的变动

### 示例

```bash
feat(parser): add support for nested bookmark folders

Implement recursive parsing of bookmark folders to handle
complex bookmark structures with multiple levels.

Closes #123
```

```bash
fix(checker): handle timeout errors gracefully

Add proper exception handling for request timeouts to
prevent crashes when checking slow URLs.

Resolves #456
```

```bash
docs: update README with installation instructions

Added detailed installation steps for both UV and pip
package managers.
```

## 常见问题

### Q: 我需要先运行所有检查吗？
A: 建议在提交前运行所有检查，pre-commit 钩子会自动运行大部分检查。

### Q: 如何添加新的测试？
A: 在 `tests/` 目录下创建测试文件，使用 `test_*.py` 命名规范。

### Q: 如何处理依赖？
A: 更新 `pyproject.toml` 中的 `dependencies` 或 `dev-dependencies` 部分。

### Q: 测试失败怎么办？
A: 查看测试输出，修复代码或测试，确保所有测试通过。

## 感谢

感谢所有为本项目做出贡献的开发者！您的贡献使这个项目变得更好。

如果您有任何问题，请在 GitHub 上创建 Issue 或参与讨论。

---

再次感谢您的贡献！🎉
