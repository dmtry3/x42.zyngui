#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""x42-eq - Parametric Equalizer Stereo Touch Widget for Zynthian (ZynthianTouchWidget)."""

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


class zynthian_widget_x42_fil4_stereo(_base_mod.X42TouchWidget):
    MULTI_INSTANCE = True
    PLUGIN_TITLE = 'x42-eq - Parametric Equalizer Stereo'
    VIZ_KIND = 'eq'
    SECTION_SPECS = [('Main', [('Main 1', ['gain', 'HighPass', 'HPfreq', 'HPQ']), ('Main 2', ['LowPass', 'LPfreq', 'LPQ', 'LSsec'])]), ('Tone', [('Tone 1', ['LSfreq', 'LSq', 'LSgain', 'sec1']), ('Tone 2', ['freq1', 'q1', 'gain1', 'sec2'])]), ('Shape', [('Shape 1', ['freq2', 'q2', 'gain2', 'sec3']), ('Shape 2', ['freq3', 'q3', 'gain3', 'sec4'])]), ('Mod', [('Mod 1', ['freq4', 'q4', 'gain4', 'HSsec']), ('Mod 2', ['HSfreq', 'HSq', 'HSgain'])])]
    MONITOR_SYMS = ()
