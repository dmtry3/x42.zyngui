#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""x42-comp - Dynamic Compressor Stereo Touch Widget for Zynthian (ZynthianTouchWidget)."""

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


class zynthian_widget_x42_darc_stereo(_base_mod.X42TouchWidget):
    MULTI_INSTANCE = True
    PLUGIN_TITLE = 'x42-comp - Dynamic Compressor Stereo'
    VIZ_KIND = 'dynamics'
    SECTION_SPECS = [('Main', [('Page 1', ['hold', 'inputgain', 'threshold', 'Ratio']), ('Page 2', ['attack', 'release'])])]
    MONITOR_SYMS = ('gain_min', 'gain_max', 'rms')
