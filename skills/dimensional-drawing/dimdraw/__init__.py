"""Apple 风格尺寸图模板：版式/样式与项目数据分离。"""
from .primitives import (
    P, path, line, text, arrow2, dimH, dimV, callout, vtitle, rect,
    sect, silhouette, f1, HATCH, CUT, CUT2, BLK, EVA, PH,
)
from .sheet import Sheet, wrap_html, write_html, screenshot, render, DEFAULT_CSS, TEMPLATE_ROOT
from .data import load_drawing, bind_context, interpolate, resolve

__all__ = [
    "P", "path", "line", "text", "arrow2", "dimH", "dimV", "callout", "vtitle", "rect",
    "sect", "silhouette", "f1", "HATCH", "CUT", "CUT2", "BLK", "EVA", "PH",
    "Sheet", "wrap_html", "write_html", "screenshot", "render",
    "DEFAULT_CSS", "TEMPLATE_ROOT",
    "load_drawing", "bind_context", "interpolate", "resolve",
]
