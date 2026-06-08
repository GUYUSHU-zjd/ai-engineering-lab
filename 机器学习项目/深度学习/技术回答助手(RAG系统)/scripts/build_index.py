#!/usr/bin/env python
"""构建知识库索引。

用法:
    python scripts/build_index.py langchain
    python scripts/build_index.py fastapi
    python scripts/build_index.py --all

前置条件:
    - Qdrant 已启动（默认 localhost:6333）
    - 文档已放入 domains/<name>/documents/
"""

from __future__ import annotations

import argparse
import io
import sys
from pathlib import Path

# Windows GBK 终端兼容
if sys.stdout.encoding != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

# 将项目根目录加入 Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.config import DomainConfig
from core.ingestion import build_domain_index


def main():
    parser = argparse.ArgumentParser(
        description="构建 RAG 知识库索引",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python build_index.py langchain       # 构建 LangChain 领域索引
  python build_index.py fastapi         # 构建 FastAPI 领域索引
  python build_index.py --all           # 构建全部领域索引
  python build_index.py --list          # 列出可用领域
        """,
    )
    parser.add_argument(
        "domain",
        nargs="?",
        help="领域 ID（如 langchain, fastapi）",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="构建全部领域索引",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="列出所有可用领域",
    )
    args = parser.parse_args()

    domains_dir = Path(__file__).parent.parent / "domains"

    # 发现领域
    domains = {}
    for item in domains_dir.iterdir():
        if item.is_dir() and not item.name.startswith("_") and not item.name.startswith("."):
            config_path = item / "config.yaml"
            if config_path.exists():
                try:
                    config = DomainConfig.from_yaml(config_path)
                    domains[config.domain.id] = config
                except Exception as e:
                    print(f"[WARN] 跳过 {item.name}: {e}")

    if not domains:
        print("[ERROR] 未发现任何领域。请先创建领域配置。")
        sys.exit(1)

    # --list
    if args.list:
        print("可用领域:")
        for domain_id, config in domains.items():
            print(f"  {config.domain.icon} {domain_id:20s} — {config.domain.name}")
        return

    # 选择目标领域
    targets = {}
    if args.all:
        targets = domains
    elif args.domain:
        if args.domain not in domains:
            print(f"[ERROR] 领域 '{args.domain}' 不存在。可用: {list(domains.keys())}")
            sys.exit(1)
        targets = {args.domain: domains[args.domain]}
    else:
        print("[ERROR] 请指定领域 ID，或使用 --all 构建全部。")
        print(f"可用领域: {list(domains.keys())}")
        sys.exit(1)

    # 构建索引
    for domain_id, config in targets.items():
        print(f"\n{'='*50}")
        print(f"  构建: {config.domain.icon} {config.domain.name}")
        print(f"{'='*50}")
        try:
            stats = build_domain_index(config)
            print(f"\n[OK] {config.domain.name} 索引构建完成: {stats}")
        except Exception as e:
            print(f"\n[ERROR] {config.domain.name} 构建失败: {e}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    main()
