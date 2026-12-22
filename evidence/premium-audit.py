"""冲刺档·统一度盘点：字体规格 / 圆角种数 / 可见色值数。

用法：python evidence/premium-audit.py
退出码 0 = 全部达标（字体≤3、圆角≤2、色值≤24），1 = 有超标。
"""
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)

THEME = os.path.join(BASE, "translator_theme.py")
APP = os.path.join(BASE, "app.py")
SW = os.path.join(BASE, "translator_settings_window.py")
KEY_COLOR = "#FF00FE"  # 透明色键，用户看不见，不算可见色值

字体常量名 = ("FONT", "SRC_FONT", "EN_FONT", "LBL_FONT", "TITLE_FONT", "WORD_FONT", "PHON_FONT", "POS_FONT")


def 读(路径):
    with open(路径, encoding="utf-8") as f:
        return f.read()


def 字体规格():
    规格 = set()
    for 源 in (THEME, APP, SW):
        文 = 读(源)
        for m in re.finditer(r'\(\s*"(微软雅黑|Segoe UI)"\s*(,[^)]*)?\)', 文):
            if "font" in 文[max(0, m.start() - 40): m.start()] or 源 == THEME:
                家族 = m.group(1)
                余 = (m.group(2) or "").replace('"', "").replace("'", "")
                规格.add(f"{家族}{余}".strip())
    return 规格


def 圆角种数():
    文 = 读(THEME)
    值 = set()
    for m in re.finditer(r"(?:RADIUS|SMALL_RADIUS)\s*=\s*px\((\d+)\)", 文):
        值.add(int(m.group(1)))
    for m in re.finditer(r"(?:radius|半径)\s*=\s*(?:px\()?(\d+)", 文):
        值.add(int(m.group(1)))
    return 值


def 可见色值():
    色 = set()
    for 源 in (THEME, APP, SW):
        for m in re.finditer(r"#[0-9A-Fa-f]{6}", 读(源)):
            色.add(m.group(0).upper())
    色.discard(KEY_COLOR)
    return 色


def main():
    规格 = sorted(字体规格())
    圆角 = sorted(圆角种数())
    色 = sorted(可见色值())
    print(f"字体规格: {len(规格)} 种 -> {规格}")
    print(f"圆角种数: {len(圆角)} 种 -> {圆角}")
    print(f"可见色值: {len(色)} 个 -> {', '.join(色)}")
    达标 = len(规格) <= 3 and len(圆角) <= 2 and len(色) <= 24
    print("达标" if 达标 else "未达标")
    return 0 if 达标 else 1


if __name__ == "__main__":
    sys.exit(main())
