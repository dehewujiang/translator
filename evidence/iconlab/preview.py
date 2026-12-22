"""图标候选效果图：A=系统图标字体(Segoe MDL2)  B=自绘加粗圆头线稿。浅色/深色各一排。"""
import math
from PIL import Image, ImageDraw, ImageFont

MDL2 = "C:/Windows/Fonts/segmdl2.ttf"
YH = "C:/Windows/Fonts/msyh.ttc"
SCALE = 1.25
ICON_BOX = round(28 * SCALE)   # 顶栏图标热区
GEAR_BOX = round(32 * SCALE)   # 齿轮热区
GAP = round(4 * SCALE)

LIGHT = dict(bg="#FFFFFF", edge="#E2E6EC", icon="#6B7280", accent="#2563EB")
DARK = dict(bg="#1C2025", edge="#3A424C", icon="#909AA7", accent="#9DBBFF")


def hex2rgba(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


# ---------- A：系统图标字体 ----------
def mdl2(ch, box, color, size_ratio=0.60):
    img = Image.new("RGBA", (box, box), (0, 0, 0, 0))
    f = ImageFont.truetype(MDL2, round(box * size_ratio))
    ImageDraw.Draw(img).text((box / 2, box / 2 + 1), ch, font=f, fill=hex2rgba(color), anchor="mm")
    return img


def icons_a(pal):
    return {
        "pin": mdl2("\uE840", ICON_BOX, pal["icon"]),
        "pin_on": mdl2("\uE842", ICON_BOX, pal["accent"]),
        "copy": mdl2("\uE8C8", ICON_BOX, pal["icon"]),
        "close": mdl2("\uE8BB", ICON_BOX, pal["icon"]),
        "gear": mdl2("\uE713", GEAR_BOX, pal["icon"]),
    }


# ---------- B：自绘加粗圆头线稿（4x 超采样）----------
def _roundline(d, pts, color, w):
    d.line(pts, fill=color, width=w, joint="curve")
    r = w / 2
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=color)


def _down(big, box):
    return big.resize((box, box), Image.LANCZOS)


def icon_b(kind, box, color, fill_bg=None, filled=False):
    S = 4
    c = box * S
    w = round(2.3 * SCALE * S)
    col = hex2rgba(color)
    big = Image.new("RGBA", (c, c), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    u = c / 100.0
    if kind == "close":
        _roundline(d, [(30 * u, 30 * u), (70 * u, 70 * u)], col, w)
        _roundline(d, [(70 * u, 30 * u), (30 * u, 70 * u)], col, w)
    elif kind == "copy":
        r = 7 * u
        # 后纸：描边
        d.rounded_rectangle([32 * u, 16 * u, 72 * u, 60 * u], radius=r, outline=col, width=w)
        # 前纸：填底色 + 描边，盖住交叠
        d.rounded_rectangle([26 * u, 38 * u, 66 * u, 84 * u], radius=r,
                            fill=hex2rgba(fill_bg) if fill_bg else None, outline=col, width=w)
    elif kind == "pin":
        # 经典图钉：圆头 + 梯形身 + 针，旋转 45°
        layer = Image.new("RGBA", (c, c), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        if filled:
            ld.ellipse([32 * u, 16 * u, 68 * u, 52 * u], fill=col)
            ld.polygon([(35 * u, 52 * u), (65 * u, 52 * u), (57 * u, 70 * u), (43 * u, 70 * u)], fill=col)
            ld.line([(50 * u, 70 * u), (50 * u, 88 * u)], fill=col, width=w)
            ld.ellipse([50 * u - w / 2, 88 * u - w / 2, 50 * u + w / 2, 88 * u + w / 2], fill=col)
        else:
            ld.ellipse([32 * u, 16 * u, 68 * u, 52 * u], outline=col, width=w)
            _roundline(ld, [(35 * u, 52 * u), (43 * u, 70 * u)], col, w)
            _roundline(ld, [(65 * u, 52 * u), (57 * u, 70 * u)], col, w)
            _roundline(ld, [(43 * u, 70 * u), (57 * u, 70 * u)], col, w)
            _roundline(ld, [(50 * u, 70 * u), (50 * u, 88 * u)], col, w)
        big = layer.rotate(-45, resample=Image.BICUBIC)
        d = ImageDraw.Draw(big)
    elif kind == "gear":
        cx = cy = 50 * u
        for i in range(8):
            a = math.pi / 4 * i
            x1, y1 = cx + 28 * u * math.cos(a), cy + 28 * u * math.sin(a)
            x2, y2 = cx + 42 * u * math.cos(a), cy + 42 * u * math.sin(a)
            _roundline(d, [(x1, y1), (x2, y2)], col, w)
        d.ellipse([cx - 27 * u, cy - 27 * u, cx + 27 * u, cy + 27 * u],
                  fill=hex2rgba(fill_bg), outline=col, width=w)
        d.ellipse([cx - 9 * u, cy - 9 * u, cx + 9 * u, cy + 9 * u], outline=col, width=w)
    return _down(big, box)


def icons_b(pal):
    return {
        "pin": icon_b("pin", ICON_BOX, pal["icon"], pal["bg"]),
        "pin_on": icon_b("pin", ICON_BOX, pal["accent"], pal["bg"], filled=True),
        "copy": icon_b("copy", ICON_BOX, pal["icon"], pal["bg"]),
        "close": icon_b("close", ICON_BOX, pal["icon"], pal["bg"]),
        "gear": icon_b("gear", GEAR_BOX, pal["icon"], pal["bg"]),
    }


W = 760
STRIP = 96
img = Image.new("RGB", (W, 40 + STRIP * 4 + 50), "#F7F8FA")
d = ImageDraw.Draw(img)
fcap = ImageFont.truetype(YH, 16)

y = 14
for 风格, maker in (("A 系统图标（Segoe MDL2 Assets，推荐）", icons_a), ("B 自绘加粗圆头线稿", icons_b)):
    for 名, pal in (("浅色", LIGHT), ("深色", DARK)):
        d.text((20, y), f"{风格} · {名}", font=fcap, fill="#555" if 名 == "浅色" else "#333")
        y0 = y + 26
        d.rounded_rectangle([20, y0, W - 20, y0 + STRIP - 16], radius=10,
                            fill=pal["bg"], outline=pal["edge"], width=1)
        ic = maker(pal)
        cy = y0 + (STRIP - 16) // 2
        x = W - 34
        for k in ("close", "copy", "pin", "pin_on"):
            im = ic[k]
            img.paste(im, (x - im.width, cy - im.height // 2), im)
            x -= im.width + GAP
        g = ic["gear"]
        img.paste(g, (28, cy - g.height // 2), g)
        y += STRIP + 4

img.save("evidence/iconlab/preview.png")
print("saved evidence/iconlab/preview.png", img.size)
