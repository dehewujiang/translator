"""冲刺档·界面统一与质感：前/后对比截图。

用法：TRANSLATOR_THEME=light|dark python evidence/premium-shots.py <输出目录>
截 4 张：空态 / 译文 / 词典 / 配置窗。
"""
import ctypes
import os
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
os.chdir(BASE)
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

import app as appmod
from PIL import ImageGrab
from translator_domain import Definition

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "evidence", "premium-shots")
if not os.path.isabs(OUT):
    OUT = os.path.join(BASE, OUT)
os.makedirs(OUT, exist_ok=True)

appmod.App._start_trigger = lambda s: None
appmod.App._start_tray = lambda s: None
appmod.App._start_singleton_server = lambda s: None


def grab(widget, name):
    widget.update()
    hwnd = ctypes.windll.user32.GetAncestor(widget.winfo_id(), 2)
    r = (ctypes.c_long * 4)()
    ctypes.windll.user32.GetWindowRect(hwnd, r)
    im = ImageGrab.grab(bbox=(r[0], r[1], r[2], r[3]))
    im.save(os.path.join(OUT, name))
    print("saved", name, im.size)


a = appmod.App()
a.popup()
a.root.update()
time.sleep(0.2)
grab(a.root, "01-empty.png")

a.src_text.delete("1.0", "end")
a.src_text.insert(
    "1.0",
    "One concern: copy buttons that look like links are a significant change. "
    "The actual app needs a visual check.",
)
a._dst_set(
    "有个担心：长得像链接的复制按钮是个大变化，实际界面必须肉眼检查一次，"
    "因为几何检查判断不了美丑。设计故意极简，应该看起来安静透气。"
)
a.root.update()
time.sleep(0.3)
a._refit()
a.root.update()
grab(a.root, "02-translate.png")

a._show_dict(
    Definition(
        word="resilience",
        uk="/rɪˈzɪliəns/",
        us="/rɪˈzɪliəns/",
        senses=[
            {
                "pos": "n.",
                "defs": ["恢复力，韧性", "弹性"],
                "examples": [
                    {
                        "en": "She showed great resilience in the face of failure.",
                        "zh": "面对失败，她表现出极强的韧性。",
                    }
                ],
            }
        ],
    )
)
a.root.update()
time.sleep(0.3)
grab(a.root, "03-dict.png")

a.open_settings()
a.root.update()
w = a.settings_win
w.update()
time.sleep(0.4)
grab(w, "04-settings.png")
a.on_quit()
