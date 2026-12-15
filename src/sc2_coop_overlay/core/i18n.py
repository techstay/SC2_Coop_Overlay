"""Internationalization (i18n) support for English and Simplified Chinese."""

from __future__ import annotations

import locale
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from PyQt6 import QtWidgets

SUPPORTED_LANGUAGES: dict[str, str] = {
    "en": "English",
    "zh_CN": "简体中文",
}

# Exact English -> Simplified Chinese UI translation dictionary
ZH_CN_TRANSLATIONS: dict[str, str] = {
    # Tabs
    "Settings": "设置",
    "Games": "对局",
    "Players": "玩家",
    "Weeklies": "每周突变",
    "Statistics": "统计",
    "Randomizer": "随机指挥官",
    "Twitch": "Twitch 直播",
    "Performance": "性能监控",
    "Links": "链接",
    # System tray & window
    "   Show ": "   显示 ",
    "   Quit ": "   退出 ",
    "Adding replays": "正在添加录像",
    "New release changelog": "新版本更新日志",
    # MainTab checkboxes & controls
    "Language": "语言",
    "Start with Windows": "随 Windows 启动",
    "Start minimized": "启动时最小化",
    "Minimize to tray": "关闭时最小化到托盘",
    "Enable logging": "启用日志记录",
    "Show session stats": "显示本次会话统计",
    "Show player winrates and notes": "显示队友胜率与备注",
    "Duration": "显示时长",
    "Monitor": "显示器",
    "Dark theme": "深色主题",
    "Fast expand hints": "速开分矿提示",
    "Don't show overlay on-screen": "不在屏幕上显示悬浮窗",
    "Change locations of StarCraft II account folder and screenshot folder": "更改《星际争霸 II》账号目录与截图保存目录",
    "Account folder": "账号目录",
    "Screenshot folder": "截图目录",
    "Save settings": "保存设置",
    "Apply": "应用",
    "Reset": "重置",
    "Screenshot": "截图",
    "Parse replay": "手动解析录像",
    "Show/Hide": "显示/隐藏",
    "Newer": "下一场录像",
    "Older": "上一场录像",
    "Winrates": "队友胜率",
    "Hotkeys": "快捷键",
    "Colors": "颜色设置",
    "Charts": "图表显示",
    "Army value": "部队价值",
    "Supply used": "已用人口",
    "Kill count": "击杀数量",
    "Collection rate": "采集速率",
    "Minerals banked": "晶体矿存量",
    "Vespene banked": "高能瓦斯存量",
    "Resources banked": "总资源存量",
    "Show charts": "显示图表",
    "Overlay": "悬浮窗",
    "Width": "宽度",
    "Height": "高度",
    "Font scale": "字体缩放",
    "Right offset": "右侧偏移",
    "Top offset": "顶部偏移",
    "Force width": "强制宽度",
    "StarCraft2Coop.com": "StarCraft2Coop.com 账号",
    "Account": "账号",
    "Secret key": "密钥",
    "Validate": "验证",
    "Update": "更新",
    "Downloading": "正在下载",
    "Install update": "安装更新",
    "Restart to change back to the light theme!": "需要重启应用才能切回浅色主题！",
    "Settings saved": "设置已保存",
    # GameTab
    "Map": "地图",
    "Result": "结果",
    "Date": "日期",
    "Length": "时长",
    "Commander": "指挥官",
    "Ally": "队友",
    "Difficulty": "难度",
    "Search": "搜索",
    "Filter": "筛选",
    "Show": "显示",
    "Find": "定位文件",
    "Show overlay": "显示悬浮窗",
    "Open folder": "打开目录",
    # PlayerTab
    "Player": "玩家",
    "Wins": "胜场",
    "Losses": "败场",
    "Winrate": "胜率",
    "Note": "备注",
    "Notes": "备注",
    "APM": "APM",
    "Kills": "击杀",
    # MutationTab
    "Weekly Mutation": "每周突变",
    "Mutators": "突变因子",
    "Completed": "已完成",
    "Brutal": "残酷",
    "Hard": "困难",
    "Normal": "普通",
    "Casual": "休闲",
    # StatsTab
    "Full analysis": "全量录像分析",
    "Run": "开始分析",
    "Stop": "停止",
    "Redo": "重新分析",
    "Dump": "导出数据",
    "Run at start": "启动时自动分析",
    "Games found": "已发现录像",
    "Identified players": "已识别玩家",
    "Replay date": "录像日期",
    "Game length": "对局时长",
    "Overall": "总览",
    "Commanders": "指挥官",
    "Maps": "地图",
    "Regions": "服务器区域",
    "Amon": "埃蒙",
    "Wins only": "仅看胜场",
    "All": "全部",
    # RngTab
    "Roll": "随机抽取",
    "Randomize": "随机",
    "Show on overlay": "在悬浮窗显示",
    "Prestige": "威望",
    "Select all": "全选",
    "Deselect all": "取消全选",
    # ResourceTab (Performance)
    "Show performance overlay": "显示性能监控悬浮窗",
    "Lock position": "锁定位置",
    "Unlock position": "解锁位置",
    "Reset position": "重置位置",
    # TwitchTab
    "Start bot": "启动机器人",
    "Stop bot": "停止机器人",
    "Auto start": "自动启动",
    "Channel": "频道",
    "Bot name": "机器人名称",
    "OAuth token": "OAuth 令牌",
    "Show chat": "显示聊天窗口",
    # Common
    "Close": "关闭",
    "Cancel": "取消",
    "OK": "确定",
    "Yes": "是",
    "No": "否",
    # Official SC2 Co-op CN names for CLI Markdown output
    "Victory": "胜利",
    "Defeat": "失败",
    "Raynor": "雷诺",
    "Kerrigan": "凯瑞甘",
    "Artanis": "阿塔尼斯",
    "Swann": "斯旺",
    "Zagara": "扎加拉",
    "Vorazun": "沃拉尊",
    "Karax": "凯拉克斯",
    "Abathur": "阿巴瑟",
    "Alarak": "阿拉纳克",
    "Nova": "诺娃",
    "Stukov": "斯托科夫",
    "Fenix": "菲尼克斯",
    "Dehaka": "德哈卡",
    "Han & Horner": "霍纳与汉",
    "Tychus": "泰凯斯",
    "Zeratul": "泽拉图",
    "Stetmann": "斯台特曼",
    "Mengsk": "蒙斯克",
    "Chain of Ascension": "升格之链",
    "Cradle of Death": "死亡摇篮",
    "Dead of Night": "亡者之夜",
    "Lock & Load": "天界封锁",
    "Malwarfare": "净网行动",
    "Miner Evacuation": "营救矿工",
    "Mist Opportunities": "机会渺茫",
    "Oblivion Express": "湮灭快车",
    "Part and Parcel": "聚铁成兵",
    "Rifts to Korhal": "克哈裂痕",
    "Scythe of Amon": "黑暗杀星",
    "Temple of the Past": "往日神庙",
    "The Vermillion Problem": "熔火危机",
    "Void Launch": "虚空降临",
    "Void Thrashing": "虚空撕裂",
    "Lord of the Horde": "尸群领主",
    "Merchant of Death": "死亡商人",
    "Best Buddy": "最佳伙伴",
    "Legendary Outlaw": "传奇法外之徒",
    "Desolate Queen": "荒芜女王",
    "Knowledge Seeker": "求知者",
    "Backwater Marshal": "死水元帅",
    "Lone Wolf": "独狼",
    "Siege of Storms": "风暴围城",
}

_current_language: str = "en"


def detect_system_language() -> str:
    """Detect whether the current OS locale prefers Simplified Chinese."""
    try:
        lang, _ = locale.getlocale()
        if lang and lang.lower().startswith(("zh", "chinese")):
            return "zh_CN"
    except Exception:
        pass
    return "en"


def resolve_language(language: str | None) -> str:
    """Resolve `'auto'` or invalid values to a supported language code."""
    if not language or language == "auto":
        return detect_system_language()
    return language if language in SUPPORTED_LANGUAGES else "en"


def get_language() -> str:
    """Return the active language code (`'en'` or `'zh_CN'`)."""
    return _current_language


def set_language(language: str) -> str:
    """Set the active language code and return the resolved value."""
    global _current_language
    _current_language = resolve_language(language)
    return _current_language


def translate_text(text: str, language: str | None = None) -> str:
    """Translate a known English UI string into the target language."""
    lang = resolve_language(language) if language is not None else _current_language
    if lang == "en" or not text:
        return text

    if text in ZH_CN_TRANSLATIONS:
        return ZH_CN_TRANSLATIONS[text]

    stripped = text.strip()
    if stripped in ZH_CN_TRANSLATIONS:
        leading = text[: len(text) - len(text.lstrip())]
        trailing = text[len(text.rstrip()) :]
        return f"{leading}{ZH_CN_TRANSLATIONS[stripped]}{trailing}"

    if text.startswith("The app is up to date ("):
        return text.replace("The app is up to date (", "当前已是最新版本 (", 1)
    if text.startswith("StarCraft Co-op Overlay ("):
        return text.replace("StarCraft Co-op Overlay (", "星际争霸 II 合作模式悬浮窗 (", 1)

    return text


def apply_language_to_widget(root: QtWidgets.QWidget, language: str | None = None) -> None:
    """Recursively apply the active language to a PyQt6 widget tree while preserving English originals."""
    from PyQt6 import QtGui, QtWidgets

    lang = set_language(language) if language is not None else _current_language

    def _translate_prop(obj, getter, setter, prop_name: str = "_i18n_en") -> None:
        original = obj.property(prop_name)
        if original is None:
            current = getter()
            if not isinstance(current, str) or not current:
                return
            obj.setProperty(prop_name, current)
            original = current
        translated = original if lang == "en" else translate_text(original, lang)
        if getter() != translated:
            setter(translated)

    # Window title
    _translate_prop(root, root.windowTitle, root.setWindowTitle, "_i18n_title_en")

    # Tab titles if root is a QTabWidget
    if isinstance(root, QtWidgets.QTabWidget):
        orig_tabs = root.property("_i18n_tabs_en")
        if orig_tabs is None:
            orig_tabs = [root.tabText(i) for i in range(root.count())]
            root.setProperty("_i18n_tabs_en", orig_tabs)
        for idx, orig in enumerate(orig_tabs):
            if idx < root.count():
                root.setTabText(idx, orig if lang == "en" else translate_text(orig, lang))

    # Tray actions if present
    for attr in ("show_action", "quit_action"):
        action = getattr(root, attr, None)
        if isinstance(action, QtGui.QAction):
            _translate_prop(action, action.text, action.setText)

    # Child widgets
    text_widget_types = (
        QtWidgets.QLabel,
        QtWidgets.QAbstractButton,
        QtWidgets.QGroupBox,
    )
    for child in root.findChildren(QtWidgets.QWidget):
        if isinstance(child, QtWidgets.QGroupBox):
            _translate_prop(child, child.title, child.setTitle)
        elif isinstance(child, text_widget_types):
            _translate_prop(child, child.text, child.setText)
