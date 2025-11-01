# 测试运行指南

本文档说明如何在命令行和IDE中运行 Bookmark Organizer 项目的测试。

## 📋 目录

- [前提条件](#前提条件)
- [命令行运行](#命令行运行)
- [IDE中运行](#ide中运行)
- [测试覆盖率](#测试覆盖率)
- [故障排除](#故障排除)

## 前提条件

确保已安装项目及其测试依赖：

```bash
# 安装项目（开发模式）
pip install -e ".[dev]"

# 或使用 uv
uv sync --dev
```

## 命令行运行

### 运行所有测试

```bash
# 基本命令
python -m pytest

# 详细输出
python -m pytest -v

# 显示覆盖率
python -m pytest --cov=src/bookmark_organizer --cov-report=term-missing
```

### 运行特定测试

```bash
# 运行特定文件
python -m pytest tests/test_models.py

# 运行特定测试类
python -m pytest tests/test_models.py::TestBookmarkItem

# 运行特定测试方法
python -m pytest tests/test_models.py::TestBookmarkItem::test_init_basic

# 运行匹配名称的测试
python -m pytest -k "test_init"
```

### 并行运行测试

```bash
# 使用多个进程加速测试
python -m pytest -n auto

# 指定进程数
python -m pytest -n 4
```

### 标记测试

```bash
# 只运行快速测试
python -m pytest -m "not slow"

# 只运行慢速测试
python -m pytest -m "slow"

# 只运行集成测试
python -m pytest -m "integration"

# 只运行单元测试
python -m pytest -m "unit"
```

## IDE中运行

### VSCode

#### 配置测试解释器

1. 打开命令面板 (`Ctrl+Shift+P`)
2. 输入 "Python: Select Interpreter"
3. 选择安装了项目的Python解释器

#### 创建测试配置

创建 `.vscode/settings.json`：

```json
{
    "python.testing.pytestEnabled": true,
    "python.testing.pytestArgs": [
        "tests"
    ],
    "python.testing.unittestEnabled": false,
    "python.analysis.extraPaths": [
        "src"
    ]
}
```

#### 运行测试

- **方法1**: 点击测试文件上方的 "Run Test" 按钮
- **方法2**: 使用命令面板 `Ctrl+Shift+P`，输入 "Python: Run All Tests"
- **方法3**: 右键测试文件，选择 "Run Python Test"

### PyCharm

#### 配置项目

1. File → Settings → Project → Python Interpreter
2. 选择已安装项目的解释器
3. 确保已安装 `pytest` 和其他测试依赖

#### 配置测试路径

1. Settings → Tools → Python Integrated Tools
2. Default test runner: pytest
3. Default folder: tests

#### 运行测试

- **方法1**: 右键测试文件或文件夹，选择 "Run pytest in tests/"
- **方法2**: 在测试类或方法上右键，选择 "Run 'pytest for ...'"
- **方法3**: 使用 pytest 配置文件自动发现

### 其他IDE

大多数现代Python IDE都支持pytest：

- **Vim/Neovim**: 使用 `vim-test` 插件
- **Emacs**: 使用 `pytest.el` 包
- **Sublime Text**: 使用 `Python testing` 包

## 测试覆盖率

### 生成覆盖率报告

```bash
# 终端显示覆盖率
python -m pytest --cov=src/bookmark_organizer --cov-report=term-missing

# 生成HTML报告
python -m pytest --cov=src/bookmark_organizer --cov-report=html

# 生成XML报告（用于CI/CD）
python -m pytest --cov=src/bookmark_organizer --cov-report=xml

# 同时生成多种格式
python -m pytest --cov=src/bookmark_organizer \
    --cov-report=term-missing \
    --cov-report=html:htmlcov \
    --cov-report=xml:coverage.xml
```

### 查看HTML覆盖率报告

```bash
# 生成报告后
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
start htmlcov/index.html  # Windows
```

### 覆盖率阈值

在 `pyproject.toml` 中配置：

```toml
[tool.coverage.run]
source = ["bookmark_organizer"]
fail_under = 80  # 要求至少80%覆盖率
```

## 常见测试场景

### 测试模型

```bash
python -m pytest tests/test_models.py -v
```

### 测试解析器

```bash
python -m pytest tests/test_parser.py -v
```

### 测试配置

```bash
python -m pytest tests/test_config.py -v
```

### 测试集成流程

```bash
python -m pytest tests/test_integration.py -v -s
```

### 测试所有模块（除CLI）

```bash
python -m pytest tests/ -v --ignore=tests/test_cli.py
```

## 故障排除

### 1. ModuleNotFoundError: No module named 'bookmark_organizer'

**原因**: IDE未正确设置Python路径

**解决方案**:

✅ **已修复**: `tests/conftest.py` 已添加路径修复

如果仍有问题：

```bash
# 确保包已安装
pip install -e .

# 检查PYTHONPATH
echo $PYTHONPATH  # Linux/macOS
echo %PYTHONPATH%  # Windows

# 在IDE中配置PYTHONPATH包含src目录
```

### 2. ImportError in conftest.py

**原因**: pytest配置问题

**解决方案**:

```bash
# 使用标准pytest配置
python -m pytest --verbose

# 检查pytest配置
python -m pytest --collect-only
```

### 3. 测试超时

**原因**: 网络测试或AI API调用

**解决方案**:

```bash
# 跳过慢速测试
python -m pytest -m "not slow"

# 增加超时时间
python -m pytest --timeout=300
```

### 4. 测试数据问题

**原因**: 临时文件或缓存问题

**解决方案**:

```bash
# 清理pytest缓存
python -m pytest --cache-clear

# 重新运行所有测试
python -m pytest --force-sugar
```

### 5. 依赖缺失

**原因**: 测试依赖未安装

**解决方案**:

```bash
# 安装测试依赖
pip install pytest pytest-cov pytest-mock

# 或安装完整的开发依赖
pip install -e ".[dev]"
```

## 测试开发工作流

### 1. 编写测试

```python
def test_new_feature():
    """测试新功能"""
    # Arrange - 准备测试数据
    pass

    # Act - 执行操作
    pass

    # Assert - 验证结果
    assert True
```

### 2. 运行测试

```bash
# 快速反馈
python -m pytest tests/test_specific.py -v

# 检查覆盖率
python -m pytest tests/test_specific.py --cov=src/bookmark_organizer
```

### 3. 重构测试

```bash
# 检查测试健康度
python -m pytest --durations=10

# 找出最慢的测试
python -m pytest --durations=0
```

## CI/CD 集成

### GitHub Actions

在 `.github/workflows/tests.yml` 中配置：

```yaml
name: Tests
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.9", "3.10", "3.11", "3.12"]

    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}
    - name: Install dependencies
      run: |
        pip install -e ".[dev]"
    - name: Run tests
      run: |
        python -m pytest --cov=src/bookmark_organizer --cov-report=xml
    - name: Upload coverage
      uses: codecov/codecov-action@v3
      with:
        file: ./coverage.xml
```

## 性能测试

### 基准测试

```bash
# 运行基准测试
python -m pytest tests/test_benchmark.py --benchmark-only

# 生成基准报告
python -m pytest tests/test_benchmark.py --benchmark-html=report.html
```

### 内存分析

```bash
# 使用 memory_profiler
python -m pytest --profile
```

## ✅ 检查清单

使用此清单确保测试环境正常：

- [ ] 包已安装（`pip install -e .`）
- [ ] 测试依赖已安装（`pip install -e ".[dev]"`）
- [ ] IDE配置了正确的Python解释器
- [ ] IDE配置了pytest作为测试运行器
- [ ] 可以运行单个测试
- [ ] 可以运行所有测试
- [ ] 可以生成覆盖率报告

---

更多信息请查看：
- [pytest文档](https://docs.pytest.org/)
- [coverage文档](https://coverage.readthedocs.io/)
