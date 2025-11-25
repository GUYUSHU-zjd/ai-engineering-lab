from pathlib import Path

def make_tree(
    path: Path,
    prefix: str = '',
    exclude_dirs: list[str] = None
) -> str:
    """递归打印目录树，支持排除指定目录（不递归打印其内容）
    
    Args:
        path: 要遍历的目录路径
        prefix: 当前层级的前缀（用于缩进）
        exclude_dirs: 需要排除的目录名称列表（精确匹配，大小写敏感）
    
    Returns:
        字符串形式的目录树
    """
    # 处理默认参数
    exclude_dirs = exclude_dirs or []
    
    # 如果当前目录在排除列表中，只打印目录名不递归
    if path.is_dir() and path.name in exclude_dirs:
        return f"{prefix}📁 {path.name}/\n"
    
    # 文件直接返回
    if not path.is_dir():
        return f"{prefix}📄 {path.name}\n"
    
    # 目录处理（未被排除）
    lines = [f"{prefix}📁 {path.name}/\n"]
    # 排序：目录在前，文件在后（按名称排序）
    entries = sorted(path.iterdir(), key=lambda p: (p.is_file(), p.name))
    
    for idx, entry in enumerate(entries):
        is_last = idx == len(entries) - 1
        next_prefix = prefix + ('    ' if is_last else '│   ')
        lines.append(make_tree(entry, next_prefix, exclude_dirs))
    
    return ''.join(lines)

if __name__ == '__main__':
    root = Path(r'D:\GitHub-xiangmu\data-analysis-projects\机器学习项目\深度学习\langchain-project\动漫榜单_2.2\anime_project')
    
    # 示例：排除 'temp', 'cache', 'logs' 目录
    exclude_list = ['temp', 'cache', 'logs']
    
    print(make_tree(root, exclude_dirs=exclude_list))
    
    # 可选：保存到文件
    # Path('directory_tree.txt').write_text(make_tree(root, exclude_dirs=exclude_list), encoding='utf-8')