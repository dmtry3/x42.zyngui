#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""x42-Autotune (microtonal) Touch Widget for Zynthian (ZynthianTouchWidget)."""

import importlib.util as _ilu
from pathlib import Path as _Path
import sys as _sys

_base_path = _Path(__file__).with_name("x42_touch_base.py")
_base_stamp = (_base_path.stat().st_mtime_ns, _base_path.stat().st_size)
_base_mod = _sys.modules.get("_x42_touch_base")
if getattr(_base_mod, "_source_stamp", None) != _base_stamp:
    _spec = _ilu.spec_from_file_location("_x42_touch_base", _base_path)
    _base_mod = _ilu.module_from_spec(_spec)
    _spec.loader.exec_module(_base_mod)
    _base_mod._source_stamp = _base_stamp
    _sys.modules["_x42_touch_base"] = _base_mod

MULTI_INSTANCE = True


class zynthian_widget_x42_fat1_microtonal(_base_mod.X42TouchWidget):
    MULTI_INSTANCE = True
    PLUGIN_TITLE = 'x42-Autotune (microtonal)'
    VIZ_KIND = 'pitch'
    SECTION_SPECS = [('Main', [('Main 1', ['mode', 'channelf', 'tuning', 'bias']), ('Main 2', ['filter', 'corr', 'offset', 'bendrange'])]), ('Tone', [('Tone 1', ['fastmode', 'm00', 'm01', 'm02']), ('Tone 2', ['m03', 'm04', 'm05', 'm06'])]), ('Shape', [('Shape 1', ['m07', 'm08', 'm09', 'm10']), ('Shape 2', ['m11', 'scale00', 'scale01', 'scale02'])]), ('Mod', [('Mod 1', ['scale03', 'scale04', 'scale05', 'scale06']), ('Mod 2', ['scale07', 'scale08', 'scale09', 'scale10'])]), ('Out', [('Out 1', ['scale11'])])]
    MONITOR_SYMS = ('nmask', 'nset', 'bend', 'error', 'latency')
