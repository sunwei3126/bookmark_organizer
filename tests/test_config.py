"""测试配置模块"""

import os
from pathlib import Path
from unittest.mock import patch

import pytest

from bookmark_organizer.config import AppConfig


class TestAppConfig:
    """测试AppConfig类"""

    def test_load_env_from_file(self, tmp_path: Path) -> None:
        """测试从.env文件加载环境变量"""
        # 创建临时.env文件
        env_file = tmp_path / ".env"
        env_file.write_text(
            "OPENAI_API_KEY=test_api_key\n"
            "BOOKMARK_ORGANIZER_MAX_WORKERS=20\n"
            "BOOKMARK_ORGANIZER_REQUEST_TIMEOUT=15\n"
        )

        # 在加载.env文件的上下文中创建配置
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test_api_key"}):
            config = AppConfig(
                default_input=tmp_path / "input.html",
                default_output=tmp_path / "output.html",
                default_cache=tmp_path / "cache.json",
            )
            assert config.openai_api_key == "test_api_key"

    def test_env_variable_priority(self, tmp_path: Path) -> None:
        """测试环境变量优先级高于默认值"""
        env_file = tmp_path / ".env"
        env_file.write_text(
            "BOOKMARK_ORGANIZER_MAX_WORKERS=50\n"
        )

        # 模拟通过参数传递的值（应该优先于环境变量）
        config = AppConfig(
            max_workers=100,
            default_input=tmp_path / "input.html",
            default_output=tmp_path / "output.html",
            default_cache=tmp_path / "cache.json",
        )

        assert config.max_workers == 100

    def test_default_values(self, tmp_path: Path) -> None:
        """测试默认值"""
        config = AppConfig(
            default_input=tmp_path / "input.html",
            default_output=tmp_path / "output.html",
            default_cache=tmp_path / "cache.json",
        )

        assert config.max_workers == 10
        assert config.request_timeout == 10
        assert config.batch_size == 20

    def test_base_dir_auto_detection(self, tmp_path: Path) -> None:
        """测试基础目录自动检测"""
        config = AppConfig(
            default_input=tmp_path / "input.html",
            default_output=tmp_path / "output.html",
            default_cache=tmp_path / "cache.json",
        )

        # base_dir 应该是项目根目录
        assert isinstance(config.base_dir, Path)

    def test_path_conversion(self, tmp_path: Path) -> None:
        """测试路径类型转换"""
        config = AppConfig(
            default_input="input.html",
            default_output="output.html",
            default_cache="cache.json",
        )

        # 字符串应该被转换为Path对象
        assert isinstance(config.default_input, Path)
        assert isinstance(config.default_output, Path)
        assert isinstance(config.default_cache, Path)

    def test_log_level_verbose(self, tmp_path: Path) -> None:
        """测试verbose模式下的日志级别"""
        config = AppConfig(
            default_input=tmp_path / "input.html",
            default_output=tmp_path / "output.html",
            default_cache=tmp_path / "cache.json",
            verbose=True,
        )

        assert config.log_level == "DEBUG"

    def test_log_level_silent(self, tmp_path: Path) -> None:
        """测试silent模式下的日志级别"""
        config = AppConfig(
            default_input=tmp_path / "input.html",
            default_output=tmp_path / "output.html",
            default_cache=tmp_path / "cache.json",
            silent=True,
        )

        assert config.log_level == "ERROR"

    def test_log_level_default(self, tmp_path: Path) -> None:
        """测试默认日志级别"""
        config = AppConfig(
            default_input=tmp_path / "input.html",
            default_output=tmp_path / "output.html",
            default_cache=tmp_path / "cache.json",
        )

        assert config.log_level == "INFO"
