#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
promptlib —— AI 提示词库工具（命令行 + Web 双形态）

一个功能完整的 AI 提示词管理工具，支持：
  - 分类浏览、关键词搜索（含拼音搜索、模糊匹配）
  - 查看提示词并一键复制到剪贴板
  - 添加 / 编辑 / 删除自定义提示词
  - 导出为 Markdown / CSV / JSON 文件
  - 随机推荐、库统计
  - 内置 Web 版界面（Flask）

命令行用法：
  python promptlib.py list                 # 查看所有分类
  python promptlib.py show 写作             # 查看某分类下的提示词
  python promptlib.py view 写作 文章润色     # 查看某条提示词完整内容
  python promptlib.py search 代码           # 搜索提示词（支持拼音）
  python promptlib.py add                  # 交互式添加自定义提示词
  python promptlib.py edit 写作 文章润色     # 编辑某条提示词
  python promptlib.py delete 写作 文章润色   # 删除某条提示词
  python promptlib.py export markdown       # 导出为 Markdown
  python promptlib.py export csv            # 导出为 CSV
  python promptlib.py random                # 随机推荐一条
  python promptlib.py stats                 # 查看库统计
  python promptlib.py web                   # 启动 Web 版界面

Web 用法：
  python promptlib.py web                   # 默认 http://127.0.0.1:5000
"""

import argparse
import csv
import json
import os
import random
import sys

# 提示词库文件路径（与脚本同目录）
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "prompts.json")
# 用户自定义提示词单独存储，避免与内置库混淆
USER_FILE = os.path.join(BASE_DIR, "my_prompts.json")
EXPORT_DIR = os.path.join(BASE_DIR, "exports")


# --------------------------------------------------------------------------
# 数据加载 / 保存
# --------------------------------------------------------------------------
def load_data():
    """加载内置提示词库和用户自定义提示词，合并返回。"""
    data = {}
    for path in (DATA_FILE, USER_FILE):
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                # 合并同分类
                for cat, prompts in loaded.items():
                    data.setdefault(cat, []).extend(prompts)
            except (json.JSONDecodeError, UnicodeDecodeError) as e:
                print(f"⚠️  读取 {os.path.basename(path)} 失败：{e}")
    return data


def load_user_data():
    """只加载用户自定义数据（用于编辑/删除/保存）。"""
    if os.path.exists(USER_FILE):
        try:
            with open(USER_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, UnicodeDecodeError):
            return {}
    return {}


def save_user_data(user_data):
    """保存用户自定义提示词到 my_prompts.json。"""
    with open(USER_FILE, "w", encoding="utf-8") as f:
        json.dump(user_data, f, ensure_ascii=False, indent=2)


def is_builtin(category, title):
    """判断某条提示词是否为内置（不可编辑/删除内置条目）。"""
    if not os.path.exists(DATA_FILE):
        return False
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        builtin = json.load(f)
    for p in builtin.get(category, []):
        if p["title"] == title:
            return True
    return False


# --------------------------------------------------------------------------
# 工具函数：搜索 / 复制
# --------------------------------------------------------------------------
# 内置拼音首字母映射表（覆盖提示词库中的高频词，作为 pypinyin 不可用时的降级方案）
_PINYIN_TABLE = {
    "写": "x", "作": "z", "文": "w", "章": "z", "润": "r", "色": "s",
    "周": "z", "报": "b", "总": "z", "结": "j", "标": "b", "题": "t",
    "生": "s", "成": "c", "翻": "f", "译": "y", "中": "z", "英": "y",
    "互": "h", "学": "x", "术": "s", "数": "s", "据": "j", "分": "f",
    "析": "x", "洞": "d", "察": "c", "清": "q", "洗": "x", "建": "j",
    "议": "y", "编": "b", "程": "c", "代": "d", "码": "m", "解": "j",
    "释": "s", "审": "s", "查": "c", "排": "p", "助": "z", "手": "s",
    "概": "g", "念": "n", "讲": "j", "费": "f", "曼": "m", "法": "f",
    "多": "d", "模": "m", "态": "t", "绘": "h", "画": "h", "人": "r",
    "物": "w", "肖": "x", "像": "x", "风": "f", "景": "j", "插": "c",
    "产": "c", "品": "p", "图": "t", "头": "t", "设": "s", "计": "j",
    "视": "s", "频": "p", "脚": "j", "本": "b", "音": "y", "配": "p",
    "播": "b", "客": "k", "效": "x", "描": "m", "述": "s", "转": "z",
    "换": "h", "优": "y", "化": "h", "扩": "k", "短": "d", "导": "d",
    "出": "c", "推": "t", "荐": "j", "统": "t", "随": "s", "机": "j",
    "内": "n", "容": "r", "运": "y", "营": "y", "求": "q", "职": "z",
    "场": "c", "简": "j", "历": "l", "公": "g", "办": "b", "率": "l",
    "红": "h", "书": "s", "案": "a", "会": "h", "议": "y", "纪": "j",
    "要": "y", "邮": "y", "件": "j", "待": "d", "单": "d", "摘": "z",
    "媒": "m", "体": "t", "营": "y", "销": "x", "账": "z", "号": "h",
    "小": "x", "撰": "z", "口": "k", "播": "b", "爆": "b", "款": "k",
    "朋": "p", "友": "y", "圈": "q", "自": "z", "我": "w", "介": "j",
    "绍": "s", "面": "m", "试": "s", "问": "w", "题": "t", "准": "z",
    "备": "b", "信": "x", "薪": "x", "资": "z", "谈": "t", "判": "p",
    "话": "h", "术": "s", "大": "d", "纲": "g", "摘": "z", "框": "k",
    "幻": "h", "灯": "d", "片": "p", "象": "x", "限": "x", "清": "q",
}


def pinyin_initial(text):
    """提取中文文本的拼音首字母，用于拼音搜索。

    优先使用 pypinyin 库（完整、准确），未安装时降级到内置映射表。
    未覆盖的字符返回原字符，保证英文/数字搜索仍有效。"""
    # 尝试使用 pypinyin（可选依赖）
    try:
        from pypinyin import lazy_pinyin, Style
        result = []
        for ch in text:
            if "\u4e00" <= ch <= "\u9fff":
                pys = lazy_pinyin(ch, style=Style.FIRST_LETTER)
                result.append(pys[0] if pys else ch)
            else:
                result.append(ch)
        return "".join(result)
    except ImportError:
        pass

    # 降级：内置映射表
    result = []
    for ch in text:
        if "\u4e00" <= ch <= "\u9fff":
            result.append(_PINYIN_TABLE.get(ch, ch))
        else:
            result.append(ch)
    return "".join(result)


def normalize(text):
    """统一转小写，便于不区分大小写匹配。"""
    return text.lower()


def find_prompt(data, category, title, fuzzy=True):
    """在指定分类中查找提示词，返回匹配列表（可能多条）。"""
    if category not in data:
        return []
    if not fuzzy:
        return [p for p in data[category] if p["title"] == title]
    return [p for p in data[category] if normalize(title) in normalize(p["title"])]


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
        try:
            import subprocess
            if sys.platform.startswith("win"):
                subprocess.run(["clip"], input=text.encode("gbk", "ignore"), check=False)
                copied = True
            elif sys.platform == "darwin":
                subprocess.run(["pbcopy"], input=text.encode("utf-8"), check=False)
                copied = True
            else:
                subprocess.run(["xclip", "-selection", "clipboard"],
                               input=text.encode("utf-8"), check=False)
                copied = True
        except Exception:
            copied = False
    return copied


# --------------------------------------------------------------------------
# 命令实现
# --------------------------------------------------------------------------
def cmd_list():
    """列出所有分类及其包含的提示词数量。"""
    data = load_data()
    if not data:
        print("提示词库为空，可先用 `add` 命令添加。")
        return
    total = sum(len(v) for v in data.values())
    print(f"\n📚 提示词库（共 {len(data)} 个分类，{total} 条提示词）：\n")
    for category, prompts in data.items():
        print(f"  {category:<10} ({len(prompts)} 条)")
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
    matched = find_prompt(data, category, title)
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
    print("\n" + "=" * 56)
    print(f"📌 {p['title']}")
    print(f"📝 {p.get('description', '')}")
    print("=" * 56)
    print(p["prompt"])
    print("=" * 56 + "\n")

    if copy_to_clipboard(p["prompt"]):
        print("✅ 提示词已复制到剪贴板！\n")
    else:
        print("💡 提示：安装 `pyperclip`（pip install pyperclip）可自动复制到剪贴板。\n")


def cmd_search(keyword):
    """按关键词在所有提示词中搜索，支持拼音首字母匹配。"""
    data = load_data()
    kw = normalize(keyword)
    results = []
    for category, prompts in data.items():
        for p in prompts:
            title = p["title"]
            desc = p.get("description", "")
            prompt = p["prompt"]
            haystack = normalize(category + " " + title + " " + desc + " " + prompt)
            py = normalize(pinyin_initial(category + title + desc))
            if kw in haystack or kw in py:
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
    prompt = "\n".join(lines).strip()

    user_data = load_user_data()
    user_data.setdefault(category, []).append(
        {"title": title, "description": description, "prompt": prompt}
    )
    save_user_data(user_data)
    print(f"\n✅ 已添加「{title}」到分类「{category}」\n")


def cmd_edit(category, title):
    """编辑某条自定义提示词（内置提示词不可编辑）。"""
    if is_builtin(category, title):
        print(f"\n❌ 「{title}」是内置提示词，暂不支持编辑（可通过 add 添加自定义条目）。\n")
        return
    user_data = load_user_data()
    if category not in user_data:
        print(f"\n❌ 未找到分类「{category}」\n")
        return
    for p in user_data[category]:
        if p["title"] == title:
            print(f"\n✏️  正在编辑「{title}」（直接回车表示保持不变）\n")
            new_title = input(f"标题 [{p['title']}]：").strip()
            new_desc = input(f"描述 [{p.get('description', '')}]：").strip()
            if new_title:
                p["title"] = new_title
            if new_desc:
                p["description"] = new_desc
            print("内容（输入完成后，单独一行输入 END 结束，直接 END 表示不修改）：")
            lines = []
            while True:
                line = input()
                if line.strip() == "END":
                    break
                lines.append(line)
            if lines:
                p["prompt"] = "\n".join(lines).strip()
            save_user_data(user_data)
            print(f"\n✅ 已更新「{p['title']}」\n")
            return
    print(f"\n❌ 未找到「{title}」\n")


def cmd_delete(category, title):
    """删除某条自定义提示词（内置提示词不可删除）。"""
    if is_builtin(category, title):
        print(f"\n❌ 「{title}」是内置提示词，暂不支持删除。\n")
        return
    user_data = load_user_data()
    if category not in user_data:
        print(f"\n❌ 未找到分类「{category}」\n")
        return
    for i, p in enumerate(user_data[category]):
        if p["title"] == title:
            confirm = input(f"\n⚠️  确认删除「{title}」？(y/N)：").strip().lower()
            if confirm in ("y", "yes"):
                del user_data[category][i]
                if not user_data[category]:
                    del user_data[category]
                save_user_data(user_data)
                print(f"\n✅ 已删除「{title}」\n")
            else:
                print("\n已取消。\n")
            return
    print(f"\n❌ 未找到「{title}」\n")


def cmd_random():
    """随机推荐一条提示词。"""
    data = load_data()
    flat = [(cat, p) for cat, prompts in data.items() for p in prompts]
    if not flat:
        print("\n提示词库为空。\n")
        return
    cat, p = random.choice(flat)
    print("\n🎲 随机推荐：\n")
    print("=" * 56)
    print(f"📌 [{cat}] {p['title']}")
    print(f"📝 {p.get('description', '')}")
    print("=" * 56)
    print(p["prompt"])
    print("=" * 56 + "\n")
    if copy_to_clipboard(p["prompt"]):
        print("✅ 已复制到剪贴板！\n")


def cmd_stats():
    """统计提示词库信息。"""
    data = load_data()
    if not data:
        print("\n提示词库为空。\n")
        return
    total = sum(len(v) for v in data.values())
    print("\n📊 提示词库统计：\n")
    print(f"  分类数量：{len(data)}")
    print(f"  提示词总数：{total}")
    print("\n  各分类明细：")
    for category, prompts in sorted(data.items(), key=lambda x: -len(x[1])):
        bar = "█" * len(prompts)
        print(f"    {category:<10} {len(prompts):>2} 条  {bar}")
    print()


def cmd_export(fmt):
    """导出提示词库为指定格式（markdown / csv / json）。"""
    data = load_data()
    if not data:
        print("\n提示词库为空，无可导出内容。\n")
        return

    os.makedirs(EXPORT_DIR, exist_ok=True)
    fmt = fmt.lower()

    if fmt == "markdown":
        path = os.path.join(EXPORT_DIR, "prompts.md")
        lines = ["# AI 提示词库\n", f"> 共 {len(data)} 个分类，{sum(len(v) for v in data.values())} 条提示词\n"]
        for category, prompts in data.items():
            lines.append(f"\n## {category}\n")
            for p in prompts:
                lines.append(f"### {p['title']}\n")
                if p.get("description"):
                    lines.append(f"_{p['description']}_\n")
                lines.append("```")
                lines.append(p["prompt"])
                lines.append("```\n")
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

    elif fmt == "csv":
        path = os.path.join(EXPORT_DIR, "prompts.csv")
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["分类", "标题", "描述", "提示词内容"])
            for category, prompts in data.items():
                for p in prompts:
                    writer.writerow([category, p["title"], p.get("description", ""), p["prompt"]])

    elif fmt == "json":
        path = os.path.join(EXPORT_DIR, "prompts_full.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    else:
        print(f"\n❌ 不支持的格式「{fmt}」，支持：markdown / csv / json\n")
        return

    print(f"\n✅ 已导出到：{path}\n")


def cmd_web():
    """启动 Web 版界面。"""
    try:
        from webapp import app
    except ImportError:
        print("\n❌ 未找到 webapp.py，请确认文件存在。\n")
        return
    print("\n🌐 正在启动 Web 界面...")
    print("   请在浏览器打开：http://127.0.0.1:5000\n")
    app.run(host="127.0.0.1", port=5000, debug=False)


# --------------------------------------------------------------------------
# 主入口
# --------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(
        prog="promptlib",
        description="AI 提示词库工具（命令行 + Web 双形态）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python promptlib.py list
  python promptlib.py show 写作
  python promptlib.py view 写作 文章润色
  python promptlib.py search 代码
  python promptlib.py add
  python promptlib.py edit 写作 文章润色
  python promptlib.py delete 写作 文章润色
  python promptlib.py export markdown
  python promptlib.py random
  python promptlib.py stats
  python promptlib.py web
        """,
    )
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("list", help="查看所有提示词分类")

    p_show = sub.add_parser("show", help="查看某分类下的提示词列表")
    p_show.add_argument("category", help="分类名称")

    p_view = sub.add_parser("view", help="查看某条提示词的完整内容")
    p_view.add_argument("category", help="分类名称")
    p_view.add_argument("title", help="提示词标题（支持模糊匹配）")

    p_search = sub.add_parser("search", help="按关键词搜索提示词（支持拼音）")
    p_search.add_argument("keyword", help="搜索关键词")

    sub.add_parser("add", help="交互式添加自定义提示词")

    p_edit = sub.add_parser("edit", help="编辑某条自定义提示词")
    p_edit.add_argument("category", help="分类名称")
    p_edit.add_argument("title", help="提示词标题")

    p_del = sub.add_parser("delete", help="删除某条自定义提示词")
    p_del.add_argument("category", help="分类名称")
    p_del.add_argument("title", help="提示词标题")

    p_export = sub.add_parser("export", help="导出提示词库")
    p_export.add_argument("format", help="导出格式：markdown / csv / json")

    sub.add_parser("random", help="随机推荐一条提示词")
    sub.add_parser("stats", help="查看提示词库统计")
    sub.add_parser("web", help="启动 Web 版界面")

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return

    commands = {
        "list": cmd_list,
        "show": lambda: cmd_show(args.category),
        "view": lambda: cmd_view(args.category, args.title),
        "search": lambda: cmd_search(args.keyword),
        "add": cmd_add,
        "edit": lambda: cmd_edit(args.category, args.title),
        "delete": lambda: cmd_delete(args.category, args.title),
        "export": lambda: cmd_export(args.format),
        "random": cmd_random,
        "stats": cmd_stats,
        "web": cmd_web,
    }
    commands[args.command]()


if __name__ == "__main__":
    main()
