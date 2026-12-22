"""translator_theme.py
[INPUT] 父容器、文本、命令与坐标等展示参数（由调用方传入）
[OUTPUT] 带统一样式的按钮/提示/托盘图标对象，以及字体颜色常量
[POS] 展示层之下的主题与小部件工厂，只管样子不管行为
[PROTOCOL] 纯搬运 app.py 现有代码，不改逻辑；不依赖本项目其他模块
"""

import os
import tkinter as tk

from translator_scale import UI_SCALE, px

try:
    from PIL import Image, ImageDraw, ImageFont, ImageTk
    HAS_PIL = True
except Exception:
    Image = None
    ImageDraw = None
    ImageFont = None
    ImageTk = None
    HAS_PIL = False

# 三级字号：标题 13 粗 / 正文 11 / 小字 10（全应用只用这三套）
TITLE_FONT = ("微软雅黑", 13, "bold")
FONT = ("微软雅黑", 11)
SRC_FONT = FONT
EN_FONT = FONT
LBL_FONT = ("微软雅黑", 10)
WORD_FONT = TITLE_FONT
PHON_FONT = LBL_FONT
POS_FONT = LBL_FONT
def _系统是深色():
    """读 Windows 的"应用使用浅色主题"开关；读不到就当浅色。"""
    try:
        import winreg

        k = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
        )
        try:
            v, _ = winreg.QueryValueEx(k, "AppsUseLightTheme")
        finally:
            winreg.CloseKey(k)
        return int(v) == 0
    except Exception:
        return False


_强制 = os.environ.get("TRANSLATOR_THEME", "").strip().lower()
DARK = _强制 == "dark" or (_强制 != "light" and _系统是深色())


def _启用深色应用模式():
    """让系统把本进程当深色应用（标题栏、原生对话框跟着变深）。未文档化接口，失败就忽略。"""
    try:
        import ctypes

        ctypes.WinDLL("uxtheme.dll")[135](2)  # SetPreferredAppMode(ForceDark)
    except Exception:
        pass


if DARK:
    _启用深色应用模式()

if DARK:
    MAIN_FG = "#E8EBEF"
    SUB_FG = "#B0B9C4"
    FAINT_FG = "#909AA7"
    LINE = "#262C34"
    CARD_BG = "#1C2025"
    EDGE = "#3A424C"
    HOVER_BG = "#262C34"
    ICON_FG = "#909AA7"
    SCROLL_THUMB = "#3A424C"
    SCROLL_ACTIVE = "#909AA7"
    PAGE_BG = "#15181C"
    SELECT_BG = "#26313E"
    SELECT_FG_ACCENT = "#9DBBFF"
    TIP_BG = "#2A2F36"
    TIP_FG = "#FFFFFF"
    EXAMPLE_FG = "#B0B9C4"
    DIV_HOVER = "#26313E"
    SECONDARY_HOVER = "#2E353D"
    SECONDARY_PRESS = "#3A424C"
    ACCENT_TEXT = "#9DBBFF"
    ERROR_FG = "#FF9A8A"
else:
    MAIN_FG = "#14171A"
    SUB_FG = "#4B5563"
    FAINT_FG = "#6B7280"
    LINE = "#ECEFF3"
    CARD_BG = "#FFFFFF"
    EDGE = "#E2E6EC"
    HOVER_BG = "#F4F6F8"
    ICON_FG = "#6B7280"
    SCROLL_THUMB = "#C9D0DA"
    SCROLL_ACTIVE = "#6B7280"
    PAGE_BG = "#F4F6F8"
    SELECT_BG = "#E8EFFF"
    SELECT_FG_ACCENT = "#1D4ED8"
    TIP_BG = "#2A2F36"
    TIP_FG = "#FFFFFF"
    EXAMPLE_FG = "#4B5563"
    DIV_HOVER = "#E8EFFF"
    SECONDARY_HOVER = "#ECEFF3"
    SECONDARY_PRESS = "#E2E6EC"
    ACCENT_TEXT = "#2563EB"
    ERROR_FG = "#C0392B"

ACCENT = "#2563EB"
ACCENT_HOVER = "#1D4ED8"
ACCENT_PRESS = ACCENT_HOVER
ACCENT_FG = "#FFFFFF"
KEY_COLOR = "#FF00FE"
RADIUS = px(12)          # 大圆角：卡片 + 按钮
SMALL_RADIUS = px(4)     # 小圆角：提示气泡 + 图标细节
PAD_X = px(18)
ICON_BTN = px(28)


def _hex_to_rgb(颜色):
    颜色 = 颜色.lstrip("#")
    return (int(颜色[0:2], 16), int(颜色[2:4], 16), int(颜色[4:6], 16))


def _字形图标(字, 边, 色, 比例=0.60):
    """系统图标字体（Segoe MDL2 Assets）字形居中成图；字体不可用会抛异常，由调用方退回手绘。"""
    font = ImageFont.truetype("segmdl2.ttf", max(8, round(边 * 比例)))
    画 = Image.new("RGBA", (边, 边), (0, 0, 0, 0))
    ImageDraw.Draw(画).text(
        (边 / 2, 边 / 2 + 1), 字, font=font, fill=_hex_to_rgb(色) + (255,), anchor="mm"
    )
    return ImageTk.PhotoImage(画)


def _make_tray_image():
    """64x64 蓝色圆底 + 白色译字，不依赖外部图片文件。"""
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([2, 2, 61, 61], fill=_hex_to_rgb(ACCENT) + (255,))
    try:
        # 中文用微软雅黑，找不到就用默认字体
        font = ImageFont.truetype("msyh.ttc", 30)
    except Exception:
        try:
            font = ImageFont.load_default()
        except Exception:
            font = None
    try:
        d.text((32, 33), "译", fill="white", anchor="mm", font=font)
    except Exception:
        d.text((22, 18), "译", fill="white", font=font)
    return img


def _make_app_icon():
    """窗口/任务栏图标：与托盘同一个蓝底白“译”，配置窗标题栏也用它。"""
    return ImageTk.PhotoImage(_make_tray_image())


def _图标底布(边=32):
    """透明正方形画布：所有图标共享的 32x32 可点击热区。"""
    return Image.new("RGBA", (边, 边), (0, 0, 0, 0))


def _make_copy_image(边=32):
    """复制图标：后纸纯描边 + 前纸白底填充再描边，遮挡关系才读得出来。"""
    try:
        return _字形图标("\uE8C8", 边, ICON_FG)
    except Exception:
        pass
    画 = _图标底布(边)
    d = ImageDraw.Draw(画)
    灰 = _hex_to_rgb(ICON_FG)
    中 = 边 // 2
    # 后纸（右上）：只描边，不填充
    d.rounded_rectangle(
        [中 - px(2), 中 - px(9), 中 + px(8), 中 + px(1)],
        radius=SMALL_RADIUS, outline=灰 + (255,), width=max(1, px(2)),
    )
    # 前纸（左下）：白底填充 + 描边，盖住后纸的交叠处
    d.rounded_rectangle(
        [中 - px(8), 中 - px(3), 中 + px(2), 中 + px(9)],
        radius=SMALL_RADIUS,
        fill=_hex_to_rgb(CARD_BG) + (255,),
        outline=灰 + (255,),
        width=max(1, px(2)),
    )
    return ImageTk.PhotoImage(画)


def _make_close_image(边=32):
    """关闭 ✕：两笔细线，低对比灰。"""
    try:
        return _字形图标("\uE8BB", 边, ICON_FG)
    except Exception:
        pass
    画 = _图标底布(边)
    d = ImageDraw.Draw(画)
    灰 = _hex_to_rgb(ICON_FG)
    中 = 边 // 2
    半 = px(5)
    线宽 = max(1, px(2))
    d.line([中 - 半, 中 - 半, 中 + 半, 中 + 半], fill=灰 + (255,), width=线宽, joint="curve")
    d.line([中 + 半, 中 - 半, 中 - 半, 中 + 半], fill=灰 + (255,), width=线宽, joint="curve")
    return ImageTk.PhotoImage(画)


def _make_chevron_image(展开=False, 边=32):
    """下 / 上箭头：三点折线，低对比灰。"""
    画 = _图标底布(边)
    d = ImageDraw.Draw(画)
    灰 = _hex_to_rgb(ICON_FG)
    中 = 边 // 2
    if 展开:
        点 = [(中 - px(5), 中 + px(3)), (中, 中 - px(2)), (中 + px(5), 中 + px(3))]
    else:
        点 = [(中 - px(5), 中 - px(3)), (中, 中 + px(2)), (中 + px(5), 中 - px(3))]
    d.line(点, fill=灰 + (255,), width=max(1, px(2)), joint="curve")
    return ImageTk.PhotoImage(画)


def _make_grip_image(边=32):
    """右下角拉伸手柄：三道右下斜纹，低对比灰；偏移按边长缩放，16px 也能画。"""
    画 = _图标底布(边)
    d = ImageDraw.Draw(画)
    灰 = _hex_to_rgb(ICON_FG)
    中 = 边 // 2
    步 = 边 / 32.0
    for k in (round(5 * 步), round(1 * 步), round(-3 * 步)):
        d.line(
            [中 - 2 * 步, 中 + 6 * 步 + k, 中 + 6 * 步 + k, 中 - 2 * 步],
            fill=灰 + (255,), width=max(1, round(2 * 步)), joint="curve",
        )
    return ImageTk.PhotoImage(画)


def _make_pin_image(钉住=False, 边=32):
    """图钉：斜图钉，没钉空心灰描边，钉住实心强调色，一眼区分。"""
    try:
        return _字形图标("\uE842" if 钉住 else "\uE840", 边, ACCENT_TEXT if 钉住 else ICON_FG)
    except Exception:
        pass
    画 = _图标底布(边)
    d = ImageDraw.Draw(画)
    色 = _hex_to_rgb(ACCENT) if 钉住 else _hex_to_rgb(ICON_FG)
    中 = 边 // 2
    头 = [中 + px(1), 中 - px(11), 中 + px(9), 中 - px(3)]
    线宽 = max(1, px(2))
    if 钉住:
        d.ellipse(头, fill=色 + (255,), outline=色 + (255,), width=线宽)
    else:
        d.ellipse(头, outline=色 + (255,), width=线宽)
    d.line(
        [中 + px(3), 中 - px(4), 中 - px(6), 中 + px(8)],
        fill=色 + (255,), width=线宽, joint="curve",
    )
    return ImageTk.PhotoImage(画)


def _make_gear_image(边=32):
    """齿轮：系统设置同款齿轮，线宽与其他图标一致。"""
    try:
        return _字形图标("\uE713", 边, ICON_FG, 0.62)
    except Exception:
        pass
    画 = _图标底布(边)
    d = ImageDraw.Draw(画)
    灰 = _hex_to_rgb(ICON_FG)
    中 = 边 / 2.0
    import math

    外 = px(9.0)  # 18px 外径 / 2
    根 = px(5.6)  # 齿根（机身边缘附近）
    线宽 = max(1, px(2))
    for i in range(6):
        角 = math.pi / 3 * i
        x1, y1 = 中 + 根 * math.cos(角), 中 + 根 * math.sin(角)
        x2, y2 = 中 + 外 * math.cos(角), 中 + 外 * math.sin(角)
        d.line([x1, y1, x2, y2], fill=灰 + (255,), width=max(1, px(3)))
    机身 = px(6.5)
    d.ellipse(
        [中 - 机身, 中 - 机身, 中 + 机身, 中 + 机身],
        fill=_hex_to_rgb(CARD_BG) + (255,),
        outline=灰 + (255,),
        width=线宽,
    )
    孔 = px(2.3)
    d.ellipse(
        [中 - 孔, 中 - 孔, 中 + 孔, 中 + 孔],
        outline=灰 + (255,),
        width=线宽,
    )
    return ImageTk.PhotoImage(画)


def _make_primary_button_image(状态="normal", 宽=96, 高=32, 半径=12):
    """翻译主按钮底图：圆角纯色块；Tk 原生按钮画不出圆角。"""
    色 = {"normal": ACCENT, "hover": ACCENT_HOVER, "press": ACCENT_PRESS}.get(
        状态, ACCENT
    )
    宽, 高, 半径 = px(宽), px(高), px(半径)
    超 = 3
    大 = (宽 * 超, 高 * 超)
    画 = Image.new("RGBA", 大, (0, 0, 0, 0))
    d = ImageDraw.Draw(画)
    d.rounded_rectangle(
        [0, 0, 大[0] - 1, 大[1] - 1], radius=半径 * 超, fill=_hex_to_rgb(色) + (255,)
    )
    画 = 画.resize((宽, 高), Image.LANCZOS)
    return ImageTk.PhotoImage(画)


def _make_secondary_button_image(状态="normal", 宽=96, 高=32, 半径=12):
    """次要按钮底图：圆角浅灰块；+ 新方案 / 删除 共用。"""
    色 = {"normal": HOVER_BG, "hover": SECONDARY_HOVER, "press": SECONDARY_PRESS}.get(
        状态, HOVER_BG
    )
    宽, 高, 半径 = px(宽), px(高), px(半径)
    超 = 3
    大 = (宽 * 超, 高 * 超)
    画 = Image.new("RGBA", 大, (0, 0, 0, 0))
    d = ImageDraw.Draw(画)
    d.rounded_rectangle(
        [0, 0, 大[0] - 1, 大[1] - 1], radius=半径 * 超, fill=_hex_to_rgb(色) + (255,)
    )
    画 = 画.resize((宽, 高), Image.LANCZOS)
    return ImageTk.PhotoImage(画)


def _corner_center(角, 边, 半径):
    """圆弧圆心（连续坐标，范围 0..边）：外角在 (0,0)/(边,0)/(0,边)/(边,边)。"""
    if 角 == "tl":
        return (float(半径), float(半径))
    if 角 == "tr":
        return (float(边 - 半径), float(半径))
    if 角 == "bl":
        return (float(半径), float(边 - 半径))
    return (float(边 - 半径), float(边 - 半径))


def _in_cap(角, px, py, 边, 半径):
    """像素中心是否落在需要倒圆的那块正方形里（外角边长=半径）。"""
    if 角 == "tl":
        return px < 半径 and py < 半径
    if 角 == "tr":
        return px >= 边 - 半径 and py < 半径
    if 角 == "bl":
        return px < 半径 and py >= 边 - 半径
    return px >= 边 - 半径 and py >= 边 - 半径


def _corner_kind(角, x, y, 边=px(13), 半径=RADIUS, 超=4):
    """单个低分辨率像素是 transparent/white/edge（纯计算，不碰 PIL/Tk，可单测）。

    圆弧：圆心见 _corner_center，半径=半径；描边半宽 0.6px（随缩放放大），超采样抗锯齿。
    直边：卡片边界上的那一行/列（非透明部分）固定画 1px EDGE，
    与卡片 Frame 的 highlight 边框无缝相接。
    """
    import math

    cx, cy = _corner_center(角, 边, 半径)
    中心x = x + 0.5
    中心y = y + 0.5
    半线 = 0.6 * UI_SCALE
    if _in_cap(角, 中心x, 中心y, 边, 半径):
        命中 = 0
        描边 = 0
        for j in range(超):
            for i in range(超):
                sx = x + (i + 0.5) / 超
                sy = y + (j + 0.5) / 超
                d = math.hypot(sx - cx, sy - cy)
                if abs(d - 半径) <= 半线:
                    描边 += 1
                elif d < 半径:
                    命中 += 1
        if 描边 >= 2:
            return "edge"
        if 命中 >= 超 * 超 // 2:
            return "white"
        return "transparent"
    # 直边描边：落在卡片边界上的行/列直接画边（cap 外不可能透明）
    if 角 == "tl":
        if y == 0 or x == 0:
            return "edge"
    elif 角 == "tr":
        if y == 0 or x == 边 - 1:
            return "edge"
    elif 角 == "bl":
        if y == 边 - 1 or x == 0:
            return "edge"
    else:
        if y == 边 - 1 or x == 边 - 1:
            return "edge"
    return "white"


def _make_corner_image(角, 边=px(13), 半径=RADIUS):
    """圆角遮罩：角外透明、角内填白、圆弧 1px EDGE 描边，直边各留 1px EDGE。

    角 ∈ {"tl", "tr", "bl", "br"}；直边描边与卡片 highlight 边框对齐，
    顶部/底部/左/右四条直边由卡片自身边框提供，拐角处由本图衔接。
    """
    画 = Image.new("RGBA", (边, 边), (0, 0, 0, 0))
    像素 = 画.load()
    边色 = _hex_to_rgb(EDGE)
    for y in range(边):
        for x in range(边):
            类 = _corner_kind(角, x, y, 边, 半径)
            if 类 == "edge":
                像素[x, y] = 边色 + (255,)
            elif 类 == "white":
                像素[x, y] = _hex_to_rgb(CARD_BG) + (255,)
    return ImageTk.PhotoImage(画)


def _make_tip_image(文本):
    """深色圆角气泡：整块用 PIL 画，边角靠色键抠掉，返回 PhotoImage。"""
    try:
        font = ImageFont.truetype("msyh.ttc", px(12))
    except Exception:
        font = ImageFont.load_default()
    try:
        bbox = font.getbbox(文本)
    except Exception:
        bbox = None
    if bbox:
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    else:
        tw, th = 72, 15
    pad_x, pad_y = px(8), px(4)
    W = max(1, tw + pad_x * 2)
    H = max(1, th + pad_y * 2)
    超 = 4
    # 只把圆角遮罩超采样再二值化：半透明像素盖在色键上会出粉边，
    # 而色键只能抠纯透明，所以覆盖过半才留，否则全透。
    遮 = Image.new("L", (W * 超, H * 超), 0)
    ImageDraw.Draw(遮).rounded_rectangle(
        [0, 0, W * 超 - 1, H * 超 - 1], radius=SMALL_RADIUS * 超, fill=255
    )
    遮 = 遮.resize((W, H), Image.LANCZOS).point(lambda v: 255 if v >= 128 else 0)
    画 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    画.paste(
        Image.new("RGBA", (W, H), _hex_to_rgb(TIP_BG) + (255,)), (0, 0), 遮
    )
    d = ImageDraw.Draw(画)
    tx = pad_x - (bbox[0] if bbox else 0)
    ty = pad_y - (bbox[1] if bbox else 0)
    try:
        d.text((tx, ty), 文本, fill=_hex_to_rgb(TIP_FG) + (255,), font=font)
    except Exception:
        d.text((pad_x, pad_y), 文本, fill=_hex_to_rgb(TIP_FG) + (255,), font=font)
    return ImageTk.PhotoImage(画)


class _Tip:
    """跟鼠标的小提示：图标旁边浮一句，移开就收；8 秒只是兜底。"""
    _深底 = TIP_BG

    def __init__(self, 根):
        self._根 = 根
        self._窗 = None
        self._after = None
        self._图 = None

    def show(self, 文本, x, y):
        self.hide()
        try:
            w = tk.Toplevel(self._根)
            w.overrideredirect(True)
            w.attributes("-topmost", True)
            if HAS_PIL:
                图 = _make_tip_image(文本)
                self._图 = 图
                标 = tk.Label(
                    w, image=图, bg=KEY_COLOR, bd=0, highlightthickness=0,
                    borderwidth=0, padx=0, pady=0,
                )
                标.pack()
                try:
                    w.wm_attributes("-transparentcolor", KEY_COLOR)
                except Exception:
                    # 色键不可用：退回无边框纯色方块，先保证字看得清
                    self._图 = None
                    try:
                        标.destroy()
                    except Exception:
                        pass
                    标 = tk.Label(
                        w, text=文本, font=LBL_FONT,
                        foreground=TIP_FG, background=self._深底,
                        bd=0, highlightthickness=0, padx=px(8), pady=px(4),
                    )
                    标.pack()
            else:
                标 = tk.Label(
                    w, text=文本, font=LBL_FONT,
                    foreground=TIP_FG, background=self._深底,
                    bd=0, highlightthickness=0, padx=px(8), pady=px(4),
                )
                标.pack()
            w.geometry(f"+{int(x) + px(14)}+{int(y) + px(12)}")
            self._窗 = w
            self._after = self._根.after(8000, self.hide)
        except Exception:
            self._窗 = None

    def hide(self):
        try:
            if self._after is not None:
                try:
                    self._根.after_cancel(self._after)
                except Exception:
                    pass
                self._after = None
        except Exception:
            pass
        窗, self._窗 = self._窗, None
        try:
            if 窗 is not None:
                窗.destroy()
        except Exception:
            pass
