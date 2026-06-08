#!/usr/bin/env python
"""开发者工具箱 —— 项目状态检查、快速启动、诊断。

用法:
    python scripts/dev.py status       # 检查项目状态
    python scripts/dev.py setup        # 交互式初始化向导
    python scripts/dev.py serve        # 启动 API 服务（带前置检查）
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Windows GBK 终端兼容：强制 UTF-8 输出
import io
if sys.stdout.encoding != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from core.settings import settings


# ═══════════════════════════════════════════════════════════════════
# 状态检查
# ═══════════════════════════════════════════════════════════════════

def _check_python_package(package: str) -> bool:
    try:
        __import__(package)
        return True
    except ImportError:
        return False


def _check_service(host: str, port: int, label: str) -> bool:
    import socket
    try:
        sock = socket.create_connection((host, port), timeout=2)
        sock.close()
        return True
    except Exception:
        return False


def cmd_status():
    """检查项目各项状态"""
    print("🔍 项目状态检查\n")

    # Python 环境
    print(f"  Python:     {sys.version.split()[0]:>20}")

    # .env 文件
    env_exists = (PROJECT_ROOT / ".env").exists()
    print(f"  .env 文件:   {'✅ 存在' if env_exists else '❌ 不存在（复制 .env.example → .env）':>20}")

    # API Key
    has_deepseek = bool(settings.deepseek_api_key)
    has_openai = bool(settings.openai_api_key)
    print(f"  LLM Key:     {'✅ DeepSeek' if has_deepseek else '   DeepSeek' :>20}")
    if has_openai:
        print(f"               {'✅ OpenAI' :>20}")

    # 依赖
    critical_pkgs = [
        ("langchain_core", "LangChain"),
        ("qdrant_client", "Qdrant Client"),
        ("sentence_transformers", "Embedding 模型"),
        ("FlagEmbedding", "Reranker 模型"),
        ("fastapi", "FastAPI"),
        ("redis", "Redis Client"),
    ]
    print(f"\n  📦 核心依赖:")
    for pkg, label in critical_pkgs:
        ok = _check_python_package(pkg)
        print(f"    {'✅' if ok else '❌':>4} {label}")

    # 基础设施服务
    from urllib.parse import urlparse
    qdrant_url = urlparse(settings.qdrant_url)
    redis_url = urlparse(settings.redis_url)

    print(f"\n  🏗️  基础设施:")
    qdrant_ok = _check_service(qdrant_url.hostname, qdrant_url.port or 6333, "Qdrant")
    redis_ok = _check_service(redis_url.hostname, redis_url.port or 6379, "Redis")
    print(f"    {'✅' if qdrant_ok else '❌':>4} Qdrant  ({qdrant_url.hostname}:{qdrant_url.port or 6333})")
    print(f"    {'✅' if redis_ok else '❌':>4} Redis  ({redis_url.hostname}:{redis_url.port or 6379})")

    # 领域状态
    domains_dir = PROJECT_ROOT / "domains"
    print(f"\n  📚 知识领域:")
    domain_count = 0
    for item in sorted(domains_dir.iterdir()):
        if item.is_dir() and not item.name.startswith("_") and not item.name.startswith("."):
            config_path = item / "config.yaml"
            if config_path.exists():
                import yaml
                with open(config_path, encoding="utf-8") as f:
                    cfg = yaml.safe_load(f)
                name = cfg.get("domain", {}).get("name", item.name)
                icon = cfg.get("domain", {}).get("icon", "📖")

                # 检查文档
                docs_dir = item / "documents"
                doc_count = len(list(docs_dir.rglob("*"))) - 1 if docs_dir.exists() else 0  # -1 for .gitkeep
                has_bm25 = (item / "bm25_index.pkl").exists()
                has_qdrant = True  # 无法在不连接 Qdrant 时判断

                domain_count += 1
                idx_status = "✅ 已索引" if has_bm25 else "⬜ 未索引"
                print(f"    {icon} {name} ({item.name}) — {idx_status} — {doc_count} 个文档")

    if domain_count == 0:
        print(f"    (无领域 — 运行 python scripts/new_domain.py 创建)")

    # 总结
    print(f"\n{'─'*50}")
    all_ok = env_exists and (has_deepseek or has_openai) and qdrant_ok and redis_ok and domain_count > 0
    if all_ok:
        print("✅ 一切就绪，可以启动: uvicorn api.main:app --reload")
    else:
        print("⚠️  存在未就绪项。运行 'python scripts/dev.py setup' 进入设置向导")


# ═══════════════════════════════════════════════════════════════════
# 设置向导
# ═══════════════════════════════════════════════════════════════════

def cmd_setup():
    """交互式初始化向导"""
    print("🛠️  项目设置向导\n")

    # 1. 检查 .env
    env_path = PROJECT_ROOT / ".env"
    if not env_path.exists():
        print("📝 创建 .env 文件...")
        example = PROJECT_ROOT / ".env.example"
        if example.exists():
            env_path.write_text(example.read_text("utf-8"), "utf-8")
            print(f"   已从 .env.example 复制 → {env_path}")
            print(f"   ⚠️  请编辑 .env 填入你的 API Key")
        else:
            env_path.write_text("DEEPSEEK_API_KEY=\n", "utf-8")
            print(f"   已创建空白 {env_path}")
    else:
        print("✅ .env 文件已存在")

    # 2. 检查 API Key
    if not settings.deepseek_api_key and not settings.openai_api_key:
        print("\n⚠️  未检测到 API Key。请编辑 .env 文件设置:")
        print("   DEEPSEEK_API_KEY=sk-xxxxx")
        print("   或 OPENAI_API_KEY=sk-xxxxx")
    else:
        print("✅ API Key 已配置")

    # 3. 检查 Docker 基础设施
    print("\n🐳 基础设施:")
    print("   如果 Qdrant/Redis 未运行，执行:")
    print("   docker compose up -d")

    # 4. 检查领域
    domains_dir = PROJECT_ROOT / "domains"
    has_domains = any(
        item.is_dir() and not item.name.startswith("_")
        for item in domains_dir.iterdir()
    )
    if not has_domains:
        print(f"\n📚 创建领域:")
        print(f"   python scripts/new_domain.py my-domain --name '我的领域'")
    else:
        print(f"\n📚 领域就绪 ({domains_dir})")

    print(f"\n{'─'*50}")
    print("下一步:")
    print("  1. 编辑 .env 填入 API Key")
    print("  2. docker compose up -d              # 启动 Qdrant + Redis")
    print("  3. python scripts/new_domain.py ...  # 创建领域")
    print("  4. 放入文档 + python scripts/build_index.py <domain>")
    print("  5. uvicorn api.main:app --reload     # 启动服务")


# ═══════════════════════════════════════════════════════════════════
# 启动服务
# ═══════════════════════════════════════════════════════════════════

def cmd_serve():
    """启动 API 服务（带前置检查）"""
    from urllib.parse import urlparse
    import socket

    # 快速检查
    issues = []

    if not (PROJECT_ROOT / ".env").exists():
        issues.append("缺少 .env 文件（复制 .env.example → .env）")

    if not settings.deepseek_api_key and not settings.openai_api_key:
        issues.append("未配置 LLM API Key（编辑 .env）")

    qdrant_url = urlparse(settings.qdrant_url)
    try:
        sock = socket.create_connection((qdrant_url.hostname, qdrant_url.port or 6333), timeout=2)
        sock.close()
    except Exception:
        issues.append(f"Qdrant 未连接 ({qdrant_url.hostname}:{qdrant_url.port or 6333})")

    if issues:
        print("⚠️  发现问题:")
        for issue in issues:
            print(f"  - {issue}")
        print(f"\n运行 'python scripts/dev.py setup' 进入设置向导")
        return

    print("🚀 启动 API 服务...")
    import uvicorn
    uvicorn.run(
        "api.main:app",
        host=settings.host,
        port=settings.port,
        reload=True,
        log_level=settings.log_level.lower(),
    )


# ═══════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description="开发者工具箱",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", help="子命令")

    sub.add_parser("status", help="检查项目状态（环境、依赖、服务、领域）")
    sub.add_parser("setup", help="交互式初始化向导")
    sub.add_parser("serve", help="启动 API 服务（带前置检查）")

    args = parser.parse_args()

    if args.command == "status":
        cmd_status()
    elif args.command == "setup":
        cmd_setup()
    elif args.command == "serve":
        cmd_serve()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
