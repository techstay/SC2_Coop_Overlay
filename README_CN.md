# 《星际争霸 II》合作模式悬浮窗（SC2 Co-op Overlay）

[English](README.md) | **简体中文**

基于 **PyQt6**、原生 **Windows WebView2**、**httpx**（支持同步与异步）、**websockets**、**pynput**、**pydantic v2**、**loguru**、**Chart.js v4**、**s2protocol** 与 **uv** 重构的现代化《星际争霸 II》合作模式赛后统计与悬浮窗分析工具。

## 核心功能

- **赛后数据悬浮窗**：展示双方指挥官威望/精通、部队击杀分布、APM，以及部队价值、人口、击杀、采集速率与矿/气/总资源存量曲线图。
- **中英文双语界面**：支持在「设置 / Settings」页面实时切换 **English / 简体中文**，启动时自动识别系统语言并持久化保存。
- **全量录像批量分析**：自动扫描本地《星际争霸 II》录像目录，统计总胜率、各指挥官/地图表现与近期对局记录。
- **队友胜率与备注**：记录遇到过的队友胜率并添加自定义备注，开局时自动提示。
- **随机指挥官与每周突变**：内置指挥官/威望随机抽取器与每周突变因子查看工具。
- **速开分矿提示与性能监控**：支持速开提示浮层以及实时 CPU/内存/网络监控悬浮窗。
- **Twitch 直播机器人**：支持可选的 Twitch IRC 弹幕互动命令。

## 运行环境

- Windows（x86_64）
- Python **3.11 – 3.14**（通过 [uv](https://docs.astral.sh/uv/) 自动管理）

## 快速开始

### 通过 Scoop 一键安装（Windows）

```powershell
scoop bucket add sc2-coop-overlay https://github.com/techstay/SC2_Coop_Overlay; scoop install sc2-coop-overlay/sc2-coop-overlay
```

### 从源码运行

```bash
# 安装依赖并创建虚拟环境
uv sync

# 启动桌面 GUI 程序
uv run sc2-coop-overlay
```

## 智能体与自动化命令行接口（Agent CLI）

AI 智能体或脚本可以直接调用内置命令行，获取结构化的近期合作对局数据（纯 JSON / Markdown）或离屏渲染出带 Chart.js v4 曲线图的高清 PNG 战报图：

```bash
# 分析最近 5 场合作对局（输出纯 JSON 或 Markdown 表格）
uv run sc2-coop-overlay recent -n 5 --format json
uv run sc2-coop-overlay recent -n 5 --format markdown

# 深度分析最近一场合作录像（可选附带时间序列数组与单位击杀明细）
uv run sc2-coop-overlay analyze --latest --include-series

# 无头离屏渲染赛后悬浮窗 + 曲线图为 PNG 截图（stdout 返回图片路径与对局 JSON）
uv run sc2-coop-overlay render --latest -o latest_overlay.png
```

也可以以模块方式启动：

```bash
uv run python -m sc2_coop_overlay
```

## 目录结构

```text
SC2_Coop_Overlay/
├── pyproject.toml                  # 项目元数据、依赖、ruff 与 pytest 配置
├── assets/                         # 程序图标、地图缩略图与更新日志
├── layouts/                        # 悬浮窗 HTML/CSS/JS 前端资源与指挥官头像
├── scripts/                        # 打包与数据生成辅助脚本
├── src/
│   └── sc2_coop_overlay/
│       ├── __init__.py             # 版本号元数据
│       ├── __main__.py             # CLI 启动入口
│       ├── core/                   # 路径、配置、中英文 i18n、httpx 客户端、日志与主题
│       ├── replay/                 # s2protocol 解析器、对局分析、统计与数据字典
│       ├── services/               # 异步 WebSocket 悬浮窗服务、Twitch Bot 与随机抽取
│       └── ui/                     # PyQt6 主窗口、自定义控件与各标签页
└── tests/                          # Pytest 单元测试与 PyQt6 UI 烟雾测试
```

## 开发与测试

```bash
# 运行代码检查
uv run ruff check src tests

# 运行测试套件
uv run pytest -v
```

## 致谢

原项目由 [FluffyMaguro](https://github.com/FluffyMaguro/SC2_Coop_Overlay) 开发。本现代化版本升级了 PyQt6、`httpx`、新版 `websockets` 异步服务端、中英文双语界面、`s2protocol` 的 Python 3.14 兼容层以及标准 `src/` 分层包结构。
