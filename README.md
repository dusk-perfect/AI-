# promptlib — AI 提示词库命令行工具

一个轻量级的 AI 提示词管理工具，用 Python 标准库编写，无需复杂依赖即可运行。内置写作、翻译、数据分析、编程、学习五大类实用提示词，支持搜索、复制和自定义扩展。

## ✨ 功能特性

- 📚 **分类浏览** — 一键查看所有提示词分类及数量
- 🔍 **关键词搜索** — 快速定位需要的提示词
- 📋 **一键复制** — 查看提示词时自动复制到剪贴板，开箱即用
- ➕ **自定义扩展** — 交互式添加自己的提示词，独立存储不污染内置库
- 🪶 **零依赖** — 纯 Python 标准库，跨平台（Windows / macOS / Linux）

## 🚀 快速开始

```bash
# 克隆仓库
git clone https://github.com/Dusk-Perfect/promptlib.git
cd promptlib

# 直接运行（需要 Python 3.6+）
python promptlib.py list
```

## 📖 使用说明

| 命令 | 说明 | 示例 |
|------|------|------|
| `list` | 查看所有分类 | `python promptlib.py list` |
| `show <分类>` | 查看某分类下的提示词 | `python promptlib.py show 写作` |
| `view <分类> <标题>` | 查看完整提示词内容 | `python promptlib.py view 编程 代码解释` |
| `search <关键词>` | 搜索提示词 | `python promptlib.py search 数据` |
| `add` | 交互式添加自定义提示词 | `python promptlib.py add` |

> 💡 提示词中的 `{内容}`、`{数据}` 等为占位符，使用时替换成你的实际内容即可。

## 📁 项目结构

```
promptlib/
├── promptlib.py      # 主程序
├── prompts.json      # 内置提示词库
├── my_prompts.json   # 用户自定义提示词（add 命令生成）
└── README.md         # 项目说明
```

## 🛠 技术实现

- **数据存储**：JSON 文件，`prompts.json` 存内置库，`my_prompts.json` 存用户自定义，互不干扰
- **命令行解析**：`argparse` 子命令模式，`list` / `show` / `view` / `search` / `add`
- **剪贴板复制**：优先调用 `pyperclip`，未安装时自动降级到系统命令（`clip` / `pbcopy`）
- **模糊匹配**：`view` 和 `search` 均支持关键词模糊匹配，输入更省心

## 🗺 后续计划

- [ ] 支持 `update` / `delete` 命令管理提示词
- [ ] 支持导入导出 Markdown 格式
- [ ] 增加更多 AI 场景提示词（图像生成、视频脚本、小红书文案等）

## 📄 许可

MIT License
