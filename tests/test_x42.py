"""Headless tests for all x42 DSP widgets in x42.zyngui.lv2."""

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "x42.zyngui.lv2"
ZYNTHIAN_UI_DIR = Path(os.environ.get("ZYNTHIAN_UI_DIR", str(ROOT.parent / "zynthian-ui")))
WIDGET_CHECK_PATH = Path("/home/demetry/.gemini/config/skills/zynthian-lv2-plugin/scripts/widget_check.py")
PLUGINS = json.loads((ROOT / "tests" / "x42_meta.json").read_text(encoding="utf-8"))


def _load_touch():
    spec_t = importlib.util.spec_from_file_location("zynthian_ui_test_touch", ZYNTHIAN_UI_DIR / "tests" / "test_widget_touch.py")
    tmod = importlib.util.module_from_spec(spec_t)
    spec_t.loader.exec_module(tmod)
    return tmod, tmod._install_fake_tk_and_base()


class X42BundleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmod, cls.touch_mod = _load_touch()

    def test_all_x42_widgets(self):
        self.assertGreaterEqual(len(PLUGINS), 12)
        for slug, name, uri, syms in PLUGINS:
            mod_name = f"zynthian_widget_{slug}"
            with self.subTest(widget=mod_name):
                spec = importlib.util.spec_from_file_location(mod_name, BUNDLE / f"{mod_name}.py")
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                cls = getattr(mod, mod_name)
                self.assertTrue(issubclass(cls, self.touch_mod.ZynthianTouchWidget))
                cdict = {s: self.tmod.FakeZCtrl(s, value=0.5) for s in syms}
                raw = {f"Raw {i//4+1}": list(cdict.values())[i:i+4] for i in range(0, len(cdict), 4)}
                proc = self.tmod.FakeProcessor(cdict, raw)
                ctrl = self.tmod.FakeControlView(proc)
                w = cls(ctrl)
                w.width, w.height = 640, 400
                w.set_processor(proc)
                w.show()
                w.redraw()
                before = len(w.widget_canvas.items)
                w.redraw()
                self.assertEqual(len(w.widget_canvas.items), before)
                self.assertFalse(w.cuia_arrow_left())
                self.assertFalse(w.cuia_arrow_right())
                w.hide()

    def test_widget_check_sample(self):
        if not WIDGET_CHECK_PATH.is_file():
            self.skipTest("widget_check.py not found")
        for mod_name in ("zynthian_widget_x42_darc_stereo", "zynthian_widget_x42_dpl_stereo", "zynthian_widget_x42_fil4_stereo"):
            with self.subTest(widget=mod_name):
                res = subprocess.run(
                    [sys.executable, str(WIDGET_CHECK_PATH), str(BUNDLE / f"{mod_name}.py"),
                     "--fixture", str(ROOT / "tests" / "widget_check_touch_fixture.py")],
                    capture_output=True, text=True, check=False,
                )
                self.assertEqual(res.returncode, 0, msg=res.stdout + "\n" + res.stderr)


if __name__ == "__main__":
    unittest.main()
