"""translator_trigger.py
[INPUT] 事件流（("按下", 时刻) / ("旁键", 时刻, 键名) / ("抬起", 时刻, 钳制键正按)）与三个参数。
[OUTPUT] 原地更新的状态字典；动作 None 或 "翻译"（第二次合格轻点时）。
[POS] 环境层纯逻辑：Ctrl 轻点状态机，零项目依赖、不 import 任何模块，离线可测。
[PROTOCOL] 合格轻点 = 按住 ≤ TAP_MAX_MS 且 期间无其它键 且 抬起时钳制键（C/V/X）未被按；
两次合格轻点间隔 ≤ DOUBLE_TAP_MS 才触发；任何不合格轻点、等待期间敲别的键、
防抖期（DEBOUNCE_MS）内的轻点，都会清掉等待态。时刻一律用秒（time.time()），
参数一律用毫秒。能力边界：本模块不碰真实键盘，事件由 app.py 的钩子回调喂进来；
全局注入按键的副作用不在本模块责任范围。
"""

TAP_MAX_MS = 400      # 按住超过这个时长算"长按"，不算轻点
DOUBLE_TAP_MS = 500   # 两下轻点的最大间隔；要调节奏只改这里
DEBOUNCE_MS = 1200    # 触发后多久内的下一次轻点直接忽略

_CTRL_NAMES = ("ctrl", "left ctrl", "right ctrl", "")


def 是控制键(键名):
    return (键名 or "").lower() in _CTRL_NAMES


def 新状态():
    """按住=当前按下的时刻；组合=按住期间出现别的键；等待=上一记合格轻点的时刻；上次触发=上次翻译时刻。"""
    return {"按住": None, "组合": False, "等待": None, "上次触发": None}


def 处理(状态, 事件, 长按上限=TAP_MAX_MS, 双击窗=DOUBLE_TAP_MS, 防抖=DEBOUNCE_MS):
    """喂一个事件，返回 (同一个状态, 动作即 None 或 "翻译")。状态会被原地修改。"""
    类 = 事件[0]

    if 类 == "按下":
        状态["按住"] = 事件[1]
        状态["组合"] = False
        return 状态, None

    if 类 == "旁键":
        if 状态["按住"] is not None:
            状态["组合"] = True          # 按住期间出现别的键：组合键挡板
        elif 状态["等待"] is not None:
            状态["等待"] = None          # 两下之间敲了别的键：取消等待
        return 状态, None

    if 类 != "抬起":
        return 状态, None
    if 状态["按住"] is None:
        return 状态, None

    按下 = 状态["按住"]
    松开 = 事件[1]
    状态["按住"] = None
    钳制正按 = bool(事件[2]) if len(事件) > 2 else False

    if (松开 - 按下) * 1000 > 长按上限 or 状态["组合"] or 钳制正按:
        状态["等待"] = None
        return 状态, None

    if 状态["上次触发"] is not None and (松开 - 状态["上次触发"]) * 1000 < 防抖:
        状态["等待"] = None
        return 状态, None

    if 状态["等待"] is not None and (松开 - 状态["等待"]) * 1000 <= 双击窗:
        状态["上次触发"] = 松开
        状态["等待"] = None
        return 状态, "翻译"

    状态["等待"] = 松开
    return 状态, None
