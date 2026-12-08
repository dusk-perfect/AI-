# promptlib — AI 提示词库工具

> 一个功能完整的 AI 提示词管理工具，同时提供**命令行**与 **Web** 两种使用方式。

内置 **9 大类、39 条**精心整理的实用提示词，覆盖写作、翻译、数据分析、编程、学习、多模态生成（AI 绘画/视频/音频）、内容运营、求职职场、办公效率等场景。支持搜索（含拼音首字母搜索）、一键复制、自定义扩展、多格式导出。

---

## ✨ 功能特性

### 命令行版
- 📚 **分类浏览** — 一键查看所有提示词分类及数量
- 🔍 **智能搜索** — 关键词搜索 + **拼音首字母搜索**（如搜 `xz` 可找到「写作」分类）
- 📋 **一键复制** — 查看提示词时自动复制到剪贴板
- ➕ **自定义扩展** — 添加 / 编辑 / 删除自己的提示词，独立存储不污染内置库
- 📤 **多格式导出** — 一键导出为 Markdown / CSV / JSON
- 🎲 **随机推荐** — 灵感枯竭时随机推荐一条
- 📊 **库统计** — 可视化查看各分类提示词数量

### Web 版
- 🌐 **网页界面** — 基于 Flask 的响应式界面，卡片式展示
- 🔎 **实时搜索** — 输入即时搜索，同样支持拼音
- 📱 **移动端适配** — 自适应手机和桌面

---

## 🚀 快速开始

### 环境要求
- Python 3.6+
- 命令行版：**零依赖**（纯标准库）
- Web 版：需要 Flask（可选，`pip install flask`）

### 命令行版使用

```bash
# 克隆仓库
git clone https://github.com/Dusk-Perfect/promptlib.git
cd promptlib

# 查看所有分类
python promptlib.py list
```

### Web 版使用

```bash
# 安装依赖（仅 Web 版需要）
pip install flask

# 启动 Web 界面
python promptlib.py web
# 浏览器打开 http://127.0.0.1:5000
```

---

## 📖 命令参考

| 命令 | 说明 | 示例 |
|------|------|------|
| `list` | 查看所有分类 | `python promptlib.py list` |
| `show <分类>` | 查看某分类下的提示词 | `python promptlib.py show 写作` |
| `view <分类> <标题>` | 查看完整提示词并复制 | `python promptlib.py view 编程 代码解释` |
| `search <关键词>` | 搜索提示词（支持拼音） | `python promptlib.py search 代码` |
| `add` | 交互式添加自定义提示词 | `python promptlib.py add` |
| `edit <分类> <标题>` | 编辑自定义提示词 | `python promptlib.py edit 写作 周报总结` |
| `delete <分类> <标题>` | 删除自定义提示词 | `python promptlib.py delete 写作 周报总结` |
| `export <格式>` | 导出（markdown/csv/json） | `python promptlib.py export markdown` |
| `random` | 随机推荐一条 | `python promptlib.py random` |
| `stats` | 查看库统计 | `python promptlib.py stats` |
| `web` | 启动 Web 版界面 | `python promptlib.py web` |

> 💡 提示词中的 `{内容}`、`{数据}`、`{主题}` 等为**占位符**，使用时替换成你的实际内容即可。

---

## 📚 内置提示词分类

| 分类 | 数量 | 覆盖场景 |
|------|------|----------|
| 多模态生成 | 12 | AI 绘画、图生图、视频脚本、音频配音 |
| 内容运营 | 5 | 小红书、公众号、短视频、朋友圈文案 |
| 求职职场 | 5 | 简历优化、自我介绍、面试准备、求职信 |
| 办公效率 | 5 | 会议纪要、邮件、PPT 大纲、文档摘要 |
| 写作 | 3 | 文章润色、周报总结、标题生成 |
| 编程 | 3 | 代码解释、代码审查、Bug 排查 |
| 翻译 | 2 | 中英互译、学术润色翻译 |
| 数据分析 | 2 | 数据洞察、数据清洗建议 |
| 学习 | 2 | 概念讲解、费曼学习法 |

---

## 📁 项目结构

```
promptlib/
├── promptlib.py          # 主程序（命令行入口 + 核心逻辑）
├── webapp.py             # Web 版 Flask 应用
├── prompts.json          # 内置提示词库（9 大类 39 条）
├── my_prompts.json       # 用户自定义提示词（add 命令生成，可 gitignore）
├── requirements.txt      # Web 版依赖（Flask）
├── templates/
│   └── index.html        # Web 版页面模板
├── static/
│   ├── style.css         # Web 版样式
│   └── app.js            # Web 版前端逻辑
├── exports/              # 导出文件目录
├── LICENSE               # MIT 开源协议
└── README.md             # 项目说明
```

---

## 🛠 技术实现

- **数据存储**：JSON 文件，`prompts.json`（内置）+ `my_prompts.json`（用户自定义）分离，互不干扰
- **命令行解析**：`argparse` 子命令模式，共 10 个子命令
- **拼音搜索**：内置常用字拼音首字母映射表，无需额外依赖实现中文拼音检索
- **剪贴板复制**：优先 `pyperclip`，未安装时自动降级到系统命令（Windows `clip` / macOS `pbcopy` / Linux `xclip`）
- **Web 框架**：Flask 提供 RESTful API（`/api/prompts`、`/api/search`），前端原生 JS 实现实时搜索与复制
- **架构设计**：核心逻辑（数据加载/搜索）与展示层（CLI/Web）分离，便于扩展

---

## 🗺 后续计划

- [ ] 支持提示词收藏 / 置顶
- [ ] 支持从 Markdown 文件批量导入提示词
- [ ] 增加更多场景提示词（AI Agent、学术科研、营销策划等）
- [ ] Web 版增加在线添加 / 编辑功能

---

## 📄 许可

[MIT License](LICENSE)
