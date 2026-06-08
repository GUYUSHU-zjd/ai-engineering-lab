#!/usr/bin/env python
"""快速创建新领域 —— 从模板复制并初始化。

用法:
    python scripts/new_domain.py pytorch --name "PyTorch 技术助手" --icon "🔥"
    python scripts/new_domain.py docker --name "Docker 技术助手"

生成的领域目录结构:
    domains/pytorch/
    ├── config.yaml       # 已填充基础信息
    ├── prompts/
    │   └── system.yaml   # 默认系统 Prompt
    ├── keywords.txt      # 空关键词（待填充）
    └── documents/        # 空文档目录（待放入文档）
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path
from datetime import datetime


TEMPLATE_DIR = Path(__file__).parent.parent / "domains" / "_template"
DOMAINS_DIR = Path(__file__).parent.parent / "domains"


def main():
    parser = argparse.ArgumentParser(
        description="快速创建新的 RAG 知识领域",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("domain_id", help="领域 ID（字母+连字符，如 pytorch, docker）")
    parser.add_argument("--name", "-n", default=None, help="领域显示名称")
    parser.add_argument("--icon", "-i", default="📖", help="领域图标（emoji）")
    parser.add_argument("--description", "-d", default="", help="领域描述")
    args = parser.parse_args()

    domain_id = args.domain_id.lower().replace(" ", "-")
    target_dir = DOMAINS_DIR / domain_id

    # 检查是否已存在
    if target_dir.exists():
        print(f"[ERROR] 领域 '{domain_id}' 已存在: {target_dir}")
        return

    # 检查模板是否存在
    if not TEMPLATE_DIR.exists():
        print(f"[ERROR] 模板目录不存在: {TEMPLATE_DIR}")
        print("请确认 domains/_template/ 目录存在")
        return

    # 复制模板
    shutil.copytree(TEMPLATE_DIR, target_dir)
    print(f"[OK] 复制模板 → {target_dir}")

    # 更新 config.yaml
    config_path = target_dir / "config.yaml"
    config_text = config_path.read_text("utf-8")

    display_name = args.name or domain_id.replace("-", " ").title()
    description = args.description or f"覆盖 {display_name} 技术文档"

    config_text = config_text.replace("id: my-domain", f"id: {domain_id}")
    config_text = config_text.replace("name: 我的技术助手", f"name: {display_name}")
    config_text = config_text.replace("description: 覆盖 XXX 技术文档", f"description: {description}")
    config_text = config_text.replace("icon: \"📖\"", f'icon: "{args.icon}"')
    config_text = config_text.replace("collection: my_domain_kb", f"collection: {domain_id}_kb")

    config_path.write_text(config_text, "utf-8")
    print(f"[OK] 更新配置 → {config_path}")

    # 初始化 keywords.txt
    keywords_path = target_dir / "keywords.txt"
    keywords_path.write_text(
        f"# {display_name} 路由关键词\n"
        f"{domain_id}\n",
        encoding="utf-8",
    )
    print(f"[OK] 初始化关键词 → {keywords_path}")

    # 更新 system prompt
    system_prompt_path = target_dir / "prompts" / "system.yaml"
    prompt_text = system_prompt_path.read_text("utf-8")
    prompt_text = prompt_text.replace(
        "You are a technical documentation expert.",
        f"You are a {display_name} technical expert, specialized in {description}."
    )
    system_prompt_path.write_text(prompt_text, "utf-8")
    print(f"[OK] 更新系统 Prompt → {system_prompt_path}")

    print(f"\n{'='*50}")
    print(f"  新领域创建完成！")
    print(f"{'='*50}")
    print(f"")
    print(f"  下一步:")
    print(f"  1. 编辑 {config_path}")
    print(f"  2. 填充 {keywords_path}")
    print(f"  3. 放入文档到 {target_dir / 'documents'}/")
    print(f"  4. 运行: python scripts/build_index.py {domain_id}")
    print(f"")


if __name__ == "__main__":
    main()
