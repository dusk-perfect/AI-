#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
promptlib —— AI 提示词库命令行工具

一个轻量级的命令行提示词管理工具，支持：
  - 查看提示词分类
  - 列出某分类下的提示词
  - 查看完整提示词内容（可一键复制）
  - 按关键词搜索提示词
  - 添加自定义提示词

用法示例：
  python promptlib.py list                 # 查看所有分类
  python promptlib.py show 写作             # 查看「写作」分类下的提示词
  python promptlib.py view 写作 文章润色     # 查看某条提示词的完整内容
  python promptlib.py search 代码           # 搜索包含「代码」的提示词
  python promptlib.py add                  # 交互式添加自定义提示词
"""

import argparse
import json
import os
import sys

# 提示词库文件路径（与脚本同目录）
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "prompts.json")
# 用户自定义提示词单独存储，避免与内置库混淆
USER_FILE = os.path.join(BASE_DIR, "my_prompts.json")


def load_data():
    """加载内置提示词库和用户自定义提示词，合并返回。"""
    data = {}
    for path in (DATA_FILE, USER_FILE):
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data.update(json.load(f))
            except (json.JSONDecodeError, UnicodeDecodeError) as e:
                print(f"⚠️  读取 {os.path.basename(path)} 失败：{e}")
    return data


def save_user_data(user_data):
    """保存用户自定义提示词到 my_prompts.json。"""
    with open(USER_FILE, "w", encoding="utf-8") as f:
        json.dump(user_data, f, ensure_ascii=False, indent=2)


def cmd_list():
    """列出所有分类及其包含的提示词数量。"""
    data = load_data()
    if not data:
        print("提示词库为空，可先用 `add` 命令添加。")
        return
    print("\n📚 提示词分类：\n")
    for category, prompts in data.items():
        print(f"  {category:<8} ({len(prompts)} 条)")
    print("\n使用 `show <分类>` 查看具体提示词。\n")


def cmd_show(category):
    """列出某个分类下的所有提示词标题。"""
    data = load_data()
    if category not in data:
        print(f"\n❌ 未找到分类「{category}」\n")
        cmd_list()
        return
    print(f"\n📂 「{category}」分类下的提示词：\n")
    for i, p in enumerate(data[category], 1):
        desc = p.get("description", "")
        print(f"  {i}. {p['title']}  —  {desc}")
    print(f"\n使用 `view {category} <标题>` 查看完整内容。\n")


def cmd_view(category, title):
    """查看某条提示词的完整内容，并尝试复制到剪贴板。"""
    data = load_data()
    if category not in data:
        print(f"\n❌ 未找到分类「{category}」\n")
        return
    # 支持按标题精确匹配或模糊匹配
    matched = [p for p in data[category] if title in p["title"]]
    if not matched:
        print(f"\n❌ 「{category}」分类下未找到「{title}」\n")
        return
    if len(matched) > 1:
        print(f"\n找到 {len(matched)} 条相关提示词，请输入更精确的标题：\n")
        for p in matched:
            print(f"  - {p['title']}")
        print()
        return

    p = matched[0]
    print("\n" + "=" * 50)
    print(f"📌 {p['title']}")
    print(f"📝 {p.get('description', '')}")
    print("=" * 50)
    print(p["prompt"])
    print("=" * 50 + "\n")

    # 尝试复制到剪贴板
    copy_to_clipboard(p["prompt"])


def copy_to_clipboard(text):
    """尝试将文本复制到系统剪贴板（跨平台）。"""
    copied = False
    try:
        import pyperclip
        pyperclip.copy(text)
        copied = True
    except ImportError:
        pass

    if not copied:
        # 降级方案：Windows 用 clip，macOS 用 pbcopy，Linux 用 xclip
        try:
            if sys.platform.startswith("win"):
                os.system(f'echo {text!r} | clip') if False else None
                import subprocess
                subprocess.run(["clip"], input=text.encode("gbk", "ignore"), check=False)
                copied = True
            elif sys.platform == "darwin":
                import subprocess
                subprocess.run(["pbcopy"], input=text.encode("utf-8"), check=False)
                copied = True
        except Exception:
            copied = False

    if copied:
        print("✅ 提示词已复制到剪贴板！\n")
    else:
        print("💡 提示：安装 `pyperclip`（pip install pyperclip）可自动复制到剪贴板。\n")


def cmd_search(keyword):
    """按关键词在所有提示词中搜索。"""
    data = load_data()
    results = []
    for category, prompts in data.items():
        for p in prompts:
            haystack = p["title"] + " " + p.get("description", "") + " " + p["prompt"]
            if keyword.lower() in haystack.lower():
                results.append((category, p))

    if not results:
        print(f"\n❌ 没有找到包含「{keyword}」的提示词\n")
        return

    print(f"\n🔍 搜索「{keyword}」找到 {len(results)} 条结果：\n")
    for category, p in results:
        print(f"  [{category}] {p['title']}  —  {p.get('description', '')}")
    print(f"\n使用 `view <分类> <标题>` 查看完整内容。\n")


def cmd_add():
    """交互式添加自定义提示词。"""
    print("\n➕ 添加自定义提示词\n")
    category = input("请输入分类名称（如：写作 / 翻译 / 自定义）：").strip()
    if not category:
        print("❌ 分类名称不能为空\n")
        return
    title = input("请输入提示词标题：").strip()
    if not title:
        print("❌ 标题不能为空\n")
        return
    description = input("请输入简短描述（可选）：").strip()
    print("请输入提示词内容（输入完成后，单独一行输入 END 结束）：")
    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)
    prompt = "\n".join(lines)

    # 加载现有用户数据并追加
    user_data = {}
    if os.path.exists(USER_FILE):
        try:
            with open(USER_FILE, "r", encoding="utf-8") as f:
                user_data = json.load(f)
        except json.JSONDecodeError:
            user_data = {}
    user_data.setdefault(category, []).append(
        {"title": title, "description": description, "prompt": prompt}
    )
    save_user_data(user_data)
    print(f"\n✅ 已添加「{title}」到分类「{category}」\n")


def main():
    parser = argparse.ArgumentParser(
        prog="promptlib",
        description="AI 提示词库命令行工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python promptlib.py list
  python promptlib.py show 写作
  python promptlib.py view 写作 文章润色
  python promptlib.py search 代码
  python promptlib.py add
        """,
    )
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("list", help="查看所有提示词分类")
    p_show = sub.add_parser("show", help="查看某分类下的提示词列表")
    p_show.add_argument("category", help="分类名称")
    p_view = sub.add_parser("view", help="查看某条提示词的完整内容")
    p_view.add_argument("category", help="分类名称")
    p_view.add_argument("title", help="提示词标题（支持模糊匹配）")
    p_search = sub.add_parser("search", help="按关键词搜索提示词")
    p_search.add_argument("keyword", help="搜索关键词")
    sub.add_parser("add", help="交互式添加自定义提示词")

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return

    if args.command == "list":
        cmd_list()
    elif args.command == "show":
        cmd_show(args.category)
    elif args.command == "view":
        cmd_view(args.category, args.title)
    elif args.command == "search":
        cmd_search(args.keyword)
    elif args.command == "add":
        cmd_add()


if __name__ == "__main__":
    main()
