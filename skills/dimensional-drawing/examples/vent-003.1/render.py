#!/usr/bin/env python3
"""渲染 VENT-003.1 示例。"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from render import build_and_render  # noqa: E402

if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    html, png = build_and_render(here / "data.toml", out_dir=here / "out")
    print("written", html, png)
