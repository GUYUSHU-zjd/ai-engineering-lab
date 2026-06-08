#!/usr/bin/env python
"""技术回答助手（RAG 系统）— 统一入口

用法:
    python main.py serve              启动 API 服务
    python main.py build <domain>     构建知识库索引
    python main.py build --all        构建全部领域索引
    python main.py new <domain>       创建新领域
    python main.py fetch <domain>     获取文档
    python main.py status             检查项目状态
    python main.py setup              交互式初始化向导
    python main.py test               运行测试
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# 添加 scripts 目录到 Python path
sys.path.insert(0, str(Path(__file__).parent / "scripts"))


def main():
    parser = argparse.ArgumentParser(
        description="技术回答助手（RAG 系统）— 统一管理工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python main.py serve                 启动 API 服务
  python main.py build langchain       构建 LangChain 索引
  python main.py new pytorch           创建 PyTorch 领域
  python main.py fetch langchain       获取 LangChain 文档
  python main.py status                检查项目状态
  python main.py setup                 初始化向导
  python main.py test                  运行测试

首次使用:
  1. cp .env.example .env              # 复制环境变量模板
  2. vim .env                          # 填入 DEEPSEEK_API_KEY
  3. docker compose up -d              # 启动 Qdrant + Redis
  4. python main.py setup              # 交互式向导
        """,
    )
    sub = parser.add_subparsers(dest="command", help="可用命令")

    # serve —— 启动服务
    sub.add_parser("serve", help="启动 API 服务（带前置检查）")

    # build —— 构建索引
    build_parser = sub.add_parser("build", help="构建知识库索引")
    build_parser.add_argument("domain", nargs="?", help="领域 ID")
    build_parser.add_argument("--all", action="store_true", help="构建全部领域")

    # new —— 创建领域
    new_parser = sub.add_parser("new", help="创建新领域")
    new_parser.add_argument("domain", help="领域 ID")
    new_parser.add_argument("--name", "-n", default=None, help="显示名称")
    new_parser.add_argument("--icon", "-i", default="📖", help="图标 emoji")
    new_parser.add_argument("--desc", "-d", default="", help="描述")

    # fetch —— 获取文档
    fetch_parser = sub.add_parser("fetch", help="获取知识库文档")
    fetch_parser.add_argument("domain", help="领域 ID")
    fetch_parser.add_argument("--repo", help="GitHub 仓库（如 langchain-ai/langchain）")
    fetch_parser.add_argument("--path", default="docs", help="仓库中文档目录")
    fetch_parser.add_argument("--local", help="本地文档目录")

    # status —— 状态检查
    sub.add_parser("status", help="检查项目状态")

    # setup —— 初始化向导
    sub.add_parser("setup", help="交互式初始化向导")

    # test —— 运行测试
    sub.add_parser("test", help="运行测试")

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return

    if args.command == "serve":
        from dev import cmd_serve; cmd_serve()

    elif args.command == "build":
        from build_index import main as build_main
        sys.argv = ["build_index.py"]
        if args.all:
            sys.argv.append("--all")
        elif args.domain:
            sys.argv.append(args.domain)
        else:
            print("请指定领域 ID 或使用 --all")
            return
        build_main()

    elif args.command == "new":
        domain_id = args.domain
        name = args.name or domain_id.replace("-", " ").title()
        from new_domain import main as new_main
        sys.argv = ["new_domain.py", domain_id, "--name", name, "--icon", args.icon]
        if args.desc:
            sys.argv.extend(["--description", args.desc])
        new_main()

    elif args.command == "fetch":
        from fetch_docs import main as fetch_main
        sys.argv = ["fetch_docs.py", args.domain]
        if args.repo:
            sys.argv.extend(["--repo", args.repo, "--path", args.path])
        elif args.local:
            sys.argv.extend(["--local", args.local])
        else:
            print("请指定 --repo 或 --local")
            return
        fetch_main()

    elif args.command == "status":
        from dev import cmd_status; cmd_status()

    elif args.command == "setup":
        from dev import cmd_setup; cmd_setup()

    elif args.command == "test":
        import subprocess
        subprocess.run([sys.executable, "-m", "pytest", "tests/", "-v"])


if __name__ == "__main__":
    main()
