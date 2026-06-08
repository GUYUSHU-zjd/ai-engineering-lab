#!/usr/bin/env python
"""从 GitHub 仓库下载官方文档（Markdown 文件）。

用法：
    # 下载 LangChain 官方文档
    python scripts/fetch_docs.py langchain --repo langchain-ai/langchain --path docs/docs

    # 下载 FastAPI 官方文档
    python scripts/fetch_docs.py fastapi --repo fastapi/fastapi --path docs

    # 从本地目录复制（不需要网络）
    python scripts/fetch_docs.py langchain --local /path/to/langchain-docs

依赖：
    pip install PyGithub（仅 GitHub 方式需要）
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

DOMAINS_DIR = Path(__file__).parent.parent / "domains"


def fetch_from_local(domain_id: str, source_dir: Path) -> int:
    """从本地目录复制文档"""
    target = DOMAINS_DIR / domain_id / "documents"
    if not source_dir.exists():
        print(f"[ERROR] 源目录不存在: {source_dir}")
        return 0

    count = 0
    for ext in ["*.md", "*.html", "*.txt"]:
        for f in source_dir.rglob(ext):
            rel = f.relative_to(source_dir)
            dest = target / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dest)
            count += 1
    return count


def fetch_from_github(domain_id: str, repo_name: str, docs_path: str) -> int:
    """从 GitHub 仓库下载文档目录"""
    try:
        from github import Github
    except ImportError:
        print("[ERROR] 需要 PyGithub: pip install PyGithub")
        print("[TIP] 也可以先用 git clone 下载仓库，再用 --local 复制")
        return 0

    target = DOMAINS_DIR / domain_id / "documents"

    print(f"[INFO] 从 GitHub 下载: {repo_name} → {docs_path}")
    print("[INFO] 首次运行可能需要 GitHub Token（设置 GITHUB_TOKEN 环境变量）")

    import os
    token = os.getenv("GITHUB_TOKEN")
    gh = Github(token) if token else Github()

    try:
        repo = gh.get_repo(repo_name)
        contents = repo.get_contents(docs_path)

        count = 0
        stack = [contents] if not isinstance(contents, list) else list(contents)

        while stack:
            item = stack.pop(0)
            if item.type == "dir":
                children = repo.get_contents(item.path)
                stack.extend(children)
            elif item.type == "file" and item.name.endswith((".md", ".html", ".txt")):
                dest = target / Path(item.path).relative_to(docs_path)
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(item.decoded_content.decode("utf-8"), encoding="utf-8")
                count += 1
                if count % 10 == 0:
                    print(f"  已下载 {count} 个文件...")

        return count

    except Exception as e:
        print(f"[ERROR] GitHub 下载失败: {e}")
        print("[TIP] 可以手动 clone 后用 --local 参数:")
        print(f"  git clone https://github.com/{repo_name}.git /tmp/repo")
        print(f"  python scripts/fetch_docs.py {domain_id} --local /tmp/repo/{docs_path}")
        return 0


def main():
    parser = argparse.ArgumentParser(
        description="从 GitHub 或本地获取知识库文档",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 从 GitHub 下载（需要网络 + PyGithub）
  python fetch_docs.py langchain --repo langchain-ai/langchain --path docs/docs

  # 从本地复制
  python fetch_docs.py langchain --local ~/Downloads/langchain-docs/

  # 先 clone 再本地复制（推荐，最稳定）
  git clone --depth 1 https://github.com/langchain-ai/langchain.git /tmp/langchain
  python fetch_docs.py langchain --local /tmp/langchain/docs/docs
        """,
    )
    parser.add_argument("domain", help="领域 ID（如 langchain, fastapi）")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--repo", help="GitHub 仓库（如 langchain-ai/langchain）")
    source.add_argument("--local", help="本地文档目录路径")
    parser.add_argument("--path", default="docs", help="仓库中文档子目录（默认 docs）")

    args = parser.parse_args()

    target_dir = DOMAINS_DIR / args.domain
    if not target_dir.exists():
        print(f"[ERROR] 领域 '{args.domain}' 不存在: {target_dir}")
        print(f"[TIP] 先创建领域: python scripts/new_domain.py {args.domain}")
        sys.exit(1)

    if args.local:
        source_path = Path(args.local)
        count = fetch_from_local(args.domain, source_path)
    else:
        count = fetch_from_github(args.domain, args.repo, args.path)

    print(f"\n[OK] 完成，共复制 {count} 个文档文件")
    print(f"[TIP] 下一步: python scripts/build_index.py {args.domain}")


if __name__ == "__main__":
    main()
