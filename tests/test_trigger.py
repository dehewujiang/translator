"""Ctrl 轻点判定的纯逻辑测试 + 接线测试。纯逻辑部分全离线；接线部分需 Windows 显示环境。

[INPUT] 事件流（按下/旁键/抬起）与参数（长按上限、双击窗、防抖）。
[OUTPUT] unittest 断言；不建托盘、不装钩子、不联网。
[POS] 守护 translator_trigger 状态机：两下合格轻点才触发；挡板与防抖语义与旧逻辑一致。
[PROTOCOL] 运行：python -m unittest discover -s tests -v
"""

import sys
import unittest
from types import SimpleNamespace

from translator_trigger import DEBOUNCE_MS, DOUBLE_TAP_MS, TAP_MAX_MS, 处理, 新状态


class 轻点判定(unittest.TestCase):
    @staticmethod
    def _轻点(状态, 按下时刻, 抬起时刻, **参数):
        处理(状态, ("按下", 按下时刻), **参数)
        return 处理(状态, ("抬起", 抬起时刻, False), **参数)

    def test_单击合格轻点只登记不触发(self):
        状态 = 新状态()
        _, 动作 = self._轻点(状态, 10.0, 10.08)
        self.assertIsNone(动作)
        self.assertAlmostEqual(状态["等待"], 10.08)

    def test_两次合格轻点在窗口内触发(self):
        状态 = 新状态()
        self._轻点(状态, 10.0, 10.08)
        _, 动作 = self._轻点(状态, 10.12, 10.20)
        self.assertEqual(动作, "翻译")
        self.assertIsNone(状态["等待"])
        self.assertAlmostEqual(状态["上次触发"], 10.20)

    def test_两次轻点间隔超窗不触发(self):
        状态 = 新状态()
        self._轻点(状态, 10.0, 10.08)
        _, 动作 = self._轻点(状态, 10.12, 10.20, 双击窗=100)
        # 间隔120ms 超过 100ms 窗：不算触发，改登记新的一击
        self.assertIsNone(动作)
        self.assertAlmostEqual(状态["等待"], 10.20)

    def test_长按不算轻点(self):
        状态 = 新状态()
        处理(状态, ("按下", 10.0))
        _, 动作 = 处理(状态, ("抬起", 10.0 + TAP_MAX_MS / 1000 + 0.01, False))
        self.assertIsNone(动作)
        self.assertIsNone(状态["等待"])

    def test_按住期间按别的键不算轻点(self):
        状态 = 新状态()
        处理(状态, ("按下", 10.0))
        处理(状态, ("旁键", 10.02, "c"))
        _, 动作 = 处理(状态, ("抬起", 10.08, False))
        self.assertIsNone(动作)
        self.assertIsNone(状态["等待"])

    def test_松开时钳制键正按不算轻点(self):
        状态 = 新状态()
        处理(状态, ("按下", 10.0))
        _, 动作 = 处理(状态, ("抬起", 10.08, True))
        self.assertIsNone(动作)
        self.assertIsNone(状态["等待"])

    def test_等待期间按别的键会取消(self):
        状态 = 新状态()
        self._轻点(状态, 10.0, 10.08)
        处理(状态, ("旁键", 10.1, "a"))
        self.assertIsNone(状态["等待"])
        # 后面再来两击才算
        self._轻点(状态, 10.3, 10.38)
        _, 动作 = self._轻点(状态, 10.4, 10.48)
        self.assertEqual(动作, "翻译")

    def test_触发后防抖期内的轻点被忽略(self):
        状态 = 新状态()
        self._轻点(状态, 10.0, 10.08)
        _, 动作 = self._轻点(状态, 10.12, 10.20)
        self.assertEqual(动作, "翻译")
        # 300 秒后…不，用秒：末尾再触发一次立刻测防抖
        _, 动作 = self._轻点(状态, 10.30, 10.38)
        self.assertIsNone(动作)
        self.assertIsNone(状态["等待"])

    def test_防抖期后双击恢复可用(self):
        状态 = 新状态()
        self._轻点(状态, 10.0, 10.08)
        self._轻点(状态, 10.12, 10.20)
        处理(状态, ("旁键", 10.21, "f"))  # 取消等待也无所谓
        后 = 10.20 + DEBOUNCE_MS / 1000 + 0.02
        self._轻点(状态, 后, 后 + 0.08)
        _, 动作 = self._轻点(状态, 后 + 0.12, 后 + 0.20)
        self.assertEqual(动作, "翻译")

    def test_窗口参数可调且语义不变(self):
        状态 = 新状态()
        self._轻点(状态, 10.0, 10.08, 双击窗=500)
        _, 动作 = self._轻点(状态, 10.12, 10.20, 双击窗=500)
        self.assertEqual(动作, "翻译")
        self.assertEqual(DOUBLE_TAP_MS, 500)
        self.assertEqual(TAP_MAX_MS, 400)
        self.assertEqual(DEBOUNCE_MS, 1200)


@unittest.skipUnless(sys.platform == "win32", "需 Windows 显示环境")
class 接线(unittest.TestCase):
    def setUp(self):
        import app as appmod

        appmod.App._start_trigger = lambda self: None
        appmod.App._start_tray = lambda self: None
        appmod.App._start_singleton_server = lambda self: None
        self.窗 = appmod.App.__new__(appmod.App)
        appmod.App.__init__(self.窗)
        self.抓 = []
        self.窗.on_manual = lambda from_hotkey=True: self.抓.append(1)

    def tearDown(self):
        try:
            self.窗.on_quit()
        except Exception:
            try:
                self.窗.root.destroy()
            except Exception:
                pass

    def _轻点(self):
        self.窗._on_ctrl_down(None)
        self.窗._on_any_key(SimpleNamespace(name="left ctrl"))
        self.窗._on_ctrl_up(None)

    def test_两下轻点才触发改写为_on_manual(self):
        self._轻点()
        self.窗.root.update()
        self.assertEqual(self.抓, [])
        self._轻点()
        self.窗.root.update()
        self.assertEqual(self.抓, [1])

    def test_单下轻点不触发(self):
        self._轻点()
        self.窗.root.update()
        self.assertEqual(self.抓, [])

    def test_组合键挡板仍生效(self):
        self._轻点()
        self.窗._on_ctrl_down(None)
        self.窗._on_any_key(SimpleNamespace(name="c"))
        self.窗._on_ctrl_up(None)
        self.窗.root.update()
        self.assertEqual(self.抓, [])

    def test_等第一下时敲别的键会取消(self):
        self._轻点()
        self.窗._on_any_key(SimpleNamespace(name="a"))
        self._轻点()
        self.窗.root.update()
        self.assertEqual(self.抓, [])


if __name__ == "__main__":
    unittest.main()
