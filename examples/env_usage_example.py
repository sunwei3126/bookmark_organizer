#!/usr/bin/env python3
"""
环境变量配置使用示例

演示如何使用 .env 文件配置项目。
"""

import os
from pathlib import Path
from bookmark_organizer.config import config

def main():
    """展示当前配置"""
    print("=" * 60)
    print("Bookmark Organizer - Current Configuration")
    print("=" * 60)

    print("\n[AI Configuration]")
    api_key_configured = config.openai_api_key and config.openai_api_key != 'sk-835453322a2b4bfb96ef8294411372e9'
    print(f"  API Key: {'Configured' if api_key_configured else 'Using default or not set'}")
    print(f"  API Base URL: {config.openai_base_url}")
    print(f"  AI Model: {config.ai_model}")

    print("\n[File Configuration]")
    print(f"  Input file: {config.default_input}")
    print(f"  Output file: {config.default_output}")
    print(f"  Cache file: {config.default_cache}")

    print("\n[Performance Configuration]")
    print(f"  Max workers: {config.max_workers}")
    print(f"  Request timeout: {config.request_timeout} seconds")
    print(f"  Batch size: {config.batch_size}")

    print("\n[Logging Configuration]")
    print(f"  Log level: {config.log_level}")
    print(f"  Verbose mode: {config.verbose}")
    print(f"  Silent mode: {config.silent}")

    print("\n" + "=" * 60)
    print("TIP: Edit .env file to modify these settings")
    print("=" * 60)

    # 检查是否存在.env文件
    env_file = Path(".env")
    if env_file.exists():
        print("\n[Status] .env file found and loaded successfully!")
    else:
        print("\n[Warning] .env file not found.")
        print("Copy .env.example to .env to get started:")
        print("  cp .env.example .env")

if __name__ == "__main__":
    main()
