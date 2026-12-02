#!/usr/bin/env python3
"""不依赖项目网格的冒烟渲染：标题栏、一条尺寸、变量表、带 [TBD] 的 NOTES。"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from dimdraw.primitives import dimH, line, vtitle
from dimdraw.sheet import Sheet, render


def main(out_dir=None):
    out_dir = Path(out_dir or Path(__file__).with_name("_smoke-out"))
    sheet = Sheet(800, 400, aria="dimdraw smoke")
    w = sheet.add
    w(vtitle(30, 40, "1 · PLAN · 冒烟测试", "SCALE 1:1 · 单位 mm · 第三角"))
    w(line(80, 140, 320, 140, "obj"))
    w(line(80, 220, 320, 220, "obj"))
    w(line(80, 140, 80, 220, "obj"))
    w(line(320, 140, 320, 220, "obj"))
    w(dimH(80, 320, 120, 140, 140, "L1 = 200"))
    sheet.add_table(30, 260, "VARIABLES · 变量表",
                    [["L1", "示例长度 200", "设计"], ["P1", "未核实孔距 [TBD]", "假设 [TBD]"]],
                    (50, 180, 80))
    sheet.add_notes(400, 260, "NOTES · 待确认 [TBD]",
                    ["[TBD] 示例未定尺寸，不得编造", "* = 用户给定；单位 mm"],
                    width=360)
    meta = {
        "title_zh": "尺寸图模板冒烟",
        "title_en": "dimdraw template smoke",
        "dwg_no": "SMOKE-001",
        "rev": "0",
        "date": "2026-11-25",
        "rev_line": "0 · 2026-11-25",
        "sheets": "1",
        "units": "mm · 3rd angle",
        "scale": "见各视图",
        "source": "tests/smoke.py",
        "description": "仅用于模板冒烟验证，不是零件图。",
        "footer_left": "<b>2026-11-25</b> | 尺寸图模板冒烟 · 勿按屏幕量取",
        "footer_right": "SMOKE-001 | 1",
        "chrome_window": [900, 700],
        "html_title": "尺寸图模板冒烟 · SMOKE-001",
    }
    key_figures = [("L1 · length", "200"), ("P1 · pitch", "[TBD]")]
    html, png = render(sheet.close_svg(), meta, key_figures, out_dir / "smoke.html",
                       out_png=True, window=(900, 700))
    if png is None or not png.is_file() or png.stat().st_size < 1000:
        raise SystemExit(f"smoke png missing or too small: {png}")
    print(f"smoke HTML+PNG OK ({png.stat().st_size} bytes)")
    return html, png


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
