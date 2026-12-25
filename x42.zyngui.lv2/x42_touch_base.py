#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""Shared ZynthianTouchWidget base for the x42 DSP LV2 plugin bundle."""

import math
import re

from zyngui.zynthian_widget_touch import (
    TouchSection,
    TouchSubpage,
    ZynthianTouchWidget,
    mix_hex,
    zctrl_norm,
)

MULTI_INSTANCE = True

VIZ_ACCENTS = {
    "dynamics": "#4ea1f3",
    "eq": "#ff922b",
    "pitch": "#cc5de8",
    "rotary": "#e5993e",
    "convolver": "#51cf66",
}


def _norm_key(name):
    return re.sub(r"[^a-z0-9]+", "_", str(name or "").strip().lower()).strip("_")


class X42TouchWidget(ZynthianTouchWidget):
    MULTI_INSTANCE = True
    SHOW_ENCODER_BADGES = False
    short_bold_cuias = ("arrow_up", "arrow_down")

    PLUGIN_TITLE = "x42"
    VIZ_KIND = "dynamics"
    SECTION_SPECS = []
    MONITOR_SYMS = ()

    def __init__(self, parent):
        super().__init__(parent)
        self._ctrl_by_norm = {}
        accent = VIZ_ACCENTS.get(self.VIZ_KIND, "#4ea1f3")
        self.pal["bg"] = "#12151b"
        self.pal["panel"] = "#1b2029"
        self.pal["panel_alt"] = "#242b37"
        self.pal["accent"] = accent
        self.pal["border"] = "#2f3847"
        self.pal["grid"] = "#222a36"
        self.pal["text"] = "#eef3fa"
        self.pal["dim"] = "#8f9eb3"
        try:
            self.widget_canvas.configure(bg=self.pal["bg"])
        except Exception:
            pass

    def font(self, size, bold=False):
        return self.fit_font("", 0, size, bold=bold)

    def _index_controls(self, processor):
        self._ctrl_by_norm = {}
        cdict = getattr(processor, "controllers_dict", None) or {}
        for k, z in cdict.items():
            if z is None:
                continue
            sym = getattr(z, "symbol", None) or k
            for cand in (_norm_key(sym), _norm_key(k)):
                if cand:
                    self._ctrl_by_norm.setdefault(cand, z)

    def _ctrl(self, key):
        return self._ctrl_by_norm.get(_norm_key(key))

    def _norm(self, key, default=0.5):
        z = self._ctrl(key)
        return zctrl_norm(z) if z is not None else default

    def _mon(self, *keys, default=0.0):
        mons = getattr(self, "monitors", None) or {}
        for k in keys:
            if k in mons:
                try:
                    return float(mons[k])
                except Exception:
                    pass
        return default

    def build_sections(self):
        self._index_controls(self.processor)
        accent = VIZ_ACCENTS.get(self.VIZ_KIND, self.pal["accent"])
        sections = []
        for sec_title, sub_specs in self.SECTION_SPECS:
            subpages = []
            for sub_title, keys in sub_specs:
                ctrls = [self._ctrl(k) for k in keys if self._ctrl(k) is not None]
                if ctrls:
                    subpages.append(TouchSubpage(sub_title, ctrls[:4]))
            if subpages:
                sections.append(TouchSection(sec_title, accent, subpages))
        return sections

    def state_snapshot(self):
        vals = tuple((k, round(zctrl_norm(z), 4)) for k, z in sorted(self._ctrl_by_norm.items()))
        mons = tuple((k, round(self._mon(k, default=0.0), 3)) for k in self.MONITOR_SYMS)
        return (self.active_section_idx, self.active_subpage_idx, self.width, self.height, vals, mons)

    def draw_custom_body(self, rx0, ry0, rx1, ry1):
        c = self.widget_canvas
        if not self._sections or self.active_section_idx >= len(self._sections):
            return
        section = self._sections[self.active_section_idx]
        if not section.subpages or self.active_subpage_idx >= len(section.subpages):
            return
        subpage = section.subpages[self.active_subpage_idx]
        w, h = rx1 - rx0, ry1 - ry0
        if w < 80 or h < 60:
            return
        accent = section.accent or self.pal["accent"]
        pad = max(4, int(min(w, h) * 0.025))
        viz_h = max(46, int(h * 0.42))
        vx0, vy0, vx1, vy1 = rx0 + pad, ry0 + pad, rx1 - pad, ry0 + pad + viz_h
        self.draw_rounded_rect(vx0, vy0, vx1, vy1, radius=8, fill="#0d1117", outline=self.pal["border"])

        en = self._ctrl("enable")
        if en is not None and (vx1 - vx0) > 140:
            self.draw_led_pill(vx1 - 68, vy0 + 5, vx1 - 6, vy0 + 25, "ON", zctrl_norm(en) >= 0.5, "#51cf66", "toggle", en)

        self._draw_viz(c, vx0 + 8, vy0 + 8, vx1 - 8, vy1 - 8, accent)

        cy0, cy1 = vy1 + pad, ry1 - pad
        if cy1 - cy0 >= 32 and subpage.controls:
            self.draw_control_grid(rx0 + pad, cy0, rx1 - pad, cy1, zctrls=subpage.controls, accent=accent)

    def _draw_viz(self, c, x0, y0, x1, y1, accent):
        w, h = x1 - x0, y1 - y0
        if w < 40 or h < 24:
            return
        mid_y = y0 + h * 0.52
        c.create_line(x0, mid_y, x1, mid_y, fill=self.pal["grid"], width=1)
        if self.VIZ_KIND == "dynamics":
            gw = max(32, int(w * 0.68))
            c.create_line(x0, y1 - 2, x0 + gw, y0 + 2, fill=self.pal["grid"], dash=(3, 3))
            thr = self._norm("threshold", 0.55)
            rat = 1.0 + self._norm("ratio", 0.4) * 9.0
            pts = []
            for i in range(25):
                t = i / 24.0
                y = t if t <= thr else thr + (t - thr) / rat
                pts.extend([x0 + t * gw, y1 - 2 - max(0.0, min(1.0, y)) * (h - 6)])
            c.create_line(*pts, fill=accent, width=2, smooth=True)
            gr = abs(self._mon("gainred", "level", default=0.0))
            gr_n = max(0.0, min(1.0, gr / 24.0))
            bx0, bx1 = x0 + gw + 14, x1 - 6
            if bx1 - bx0 >= 16:
                c.create_rectangle(bx0, y0 + 24, bx1, y1 - 12, fill="#1a2230", outline=self.pal["border"])
                bh = int((y1 - y0 - 36) * gr_n)
                if bh > 1:
                    c.create_rectangle(bx0 + 2, y0 + 24, bx1 - 2, y0 + 24 + bh, fill="#ff6b6b", outline="")
                c.create_text((bx0 + bx1) * 0.5, y1 - 5, text="GR", fill=self.pal["dim"], font=self.font(9, bold=True))
        elif self.VIZ_KIND == "eq":
            gains = [self._norm(f"gain{i}", 0.5) - 0.5 for i in (1, 2, 3, 4)]
            pts = []
            for i in range(41):
                t = i / 40.0
                val = sum(g * math.exp(-((t - (idx + 0.5) / 4.0) / 0.14) ** 2) for idx, g in enumerate(gains))
                pts.extend([x0 + t * w, max(y0 + 4, min(y1 - 4, mid_y - val * h * 0.72))])
            c.create_line(*pts, fill=accent, width=2, smooth=True)
        else:
            pts = []
            for i in range(41):
                t = i / 40.0
                env = math.exp(-t * 1.8) if self.VIZ_KIND == "convolver" else 1.0
                yy = mid_y - math.sin(t * 4.0 * math.pi) * (h * 0.34) * env
                pts.extend([x0 + t * w, yy])
            c.create_line(*pts, fill=accent, width=2, smooth=True)
        c.create_text(x0 + 2, y0 + 2, text=self.PLUGIN_TITLE, anchor="nw", fill=self.pal["dim"], font=self.font(10, bold=True))
