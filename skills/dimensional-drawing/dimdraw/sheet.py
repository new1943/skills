"""标题栏、参数条、表格、NOTES、页脚、HTML 包装，以及无头 Chrome 出 PNG。"""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from .primitives import line, svg_defs, text

TEMPLATE_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CSS = TEMPLATE_ROOT / "sheet.css"
FONTS_DIR = TEMPLATE_ROOT / "fonts"


class Sheet:
    """一张 SVG 图纸画布。先画视图，再 add_table / add_notes，最后 close_svg()。"""

    def __init__(self, width=1760, height=1700, aria="dimensional drawing"):
        self.width = width
        self.height = height
        self.out = []
        w = self.add
        w(f'<svg id="sh1" viewBox="0 0 {width} {height}" role="img" aria-label="{_esc(aria)}">')
        w(svg_defs())
        w(f'<rect x="8" y="8" width="{width - 16}" height="{height - 16}" rx="18" class="border"/>')

    def add(self, s):
        self.out.append(s)
        return s

    def add_table(self, x, y, title, rows, col_widths):
        svg, _end = table(x, y, title, rows, col_widths)
        self.add(svg)
        return self

    def add_notes(self, x, y, title, notes, width=650):
        self.add(notes_block(x, y, title, notes, width))
        return self

    def close_svg(self):
        if not self.out or self.out[-1] != "</svg>":
            self.add("</svg>")
        return "\n".join(self.out)


def table(x, y, title, rows, wd):
    """变量表 / BOM。wd 是各列宽，行高 17，与原图一致。"""
    s = [text(x, y, title, "nth", "start")]
    y += 8
    s.append(line(x, y, x + sum(wd), y, "hs"))
    for r in rows:
        y += 17
        xx = x
        for i, c in enumerate(r):
            s.append(text(xx + 2, y - 5, str(c), "tc", "start"))
            xx += wd[i]
        s.append(line(x, y, x + sum(wd), y, "hl"))
    return "".join(s), y


def notes_block(x, y, title, notes, width=650):
    s = [text(x, y, title, "nth", "start")]
    y += 8
    s.append(line(x, y, x + width, y, "hs"))
    for t in notes:
        y += 17
        s.append(text(x + 2, y - 5, t, "tc", "start"))
        s.append(line(x, y, x + width, y, "hl"))
    return "".join(s)


def font_face_css(fonts_dir=None):
    """把随模板分发的 Arimo 变量字体写成 @font-face，避免不同机器缺少该字体导致版式走样。"""
    d = Path(fonts_dir or FONTS_DIR)
    rules = []
    mapping = [
        (d / "Arimo-VariableFont_wght.ttf", "normal"),
        (d / "Arimo-Italic-VariableFont_wght.ttf", "italic"),
    ]
    for path, style in mapping:
        if path.is_file():
            u = path.resolve().as_uri()
            rules.append(
                f"@font-face{{font-family:'Arimo';src:url('{u}') format('truetype');"
                f"font-weight:100 900;font-style:{style};font-display:block}}"
            )
    return "".join(rules)


def wrap_html(svg, meta, key_figures, css_text=None, embed_fonts=True):
    """拼单文件离线 HTML：标题栏 + 关键参数条 + SVG + 页脚。"""
    css = css_text if css_text is not None else DEFAULT_CSS.read_text()
    if embed_fonts:
        css = font_face_css() + css
    title_zh = meta.get("title_zh", "")
    title_en = meta.get("title_en", "Dimensional drawing")
    dwg = meta.get("dwg_no", "")
    page_title = meta.get("html_title") or f"{title_zh} · Dimensional Drawing · {dwg}"
    desc = meta.get("description", "")
    rev = meta.get("rev", "")
    date = meta.get("date", "")
    rev_line = meta.get("rev_line") or (f"{rev} · {date}" if date else rev)
    figs = "".join(
        f'<div><div class="lbl">{_esc(a)}</div><div class="v">{_esc(b)}</div></div>'
        for a, b in _pairs(key_figures)
    )
    footer_left = meta.get("footer_left") or f"<b>{_esc(date)}</b> | {_esc(title_zh)}"
    footer_right = meta.get("footer_right") or f"{_esc(dwg)} | {_esc(str(meta.get('sheets', '1')))}"
    return (
        "<!doctype html><html lang=\"zh\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{_esc(page_title)}</title><style>{css}</style></head><body><div class=\"wrap\">\n"
        "<header class=\"tb\">\n"
        f" <div class=\"big\"><div><div class=\"lbl\">{_esc(title_en)}</div><h1>{_esc(title_zh)}</h1></div>\n"
        f" <div class=\"v\">{desc}</div></div>\n"
        f" <div><div class=\"lbl\">Dwg no.</div><div class=\"v\">{_esc(dwg)}</div></div>\n"
        f" <div><div class=\"lbl\">Rev</div><div class=\"v\">{_esc(rev_line)}</div></div>\n"
        f" <div><div class=\"lbl\">Sheets</div><div class=\"v\">{_esc(str(meta.get('sheets', '1')))}</div></div>\n"
        f" <div><div class=\"lbl\">Units</div><div class=\"v\">{_esc(meta.get('units', 'mm · 3rd angle'))}</div></div>\n"
        f" <div><div class=\"lbl\">Scale</div><div class=\"v\">{_esc(meta.get('scale', '见各视图'))}</div></div>\n"
        f" <div><div class=\"lbl\">Source</div><div class=\"v\">{_esc(meta.get('source', ''))}</div></div>\n"
        f" <div class=\"figs\">{figs}</div>\n"
        "</header>\n"
        f"<div class=\"scroll\">{svg}</div>\n"
        f"<div class=\"foot\"><span>{footer_left}</span><span>{footer_right}</span></div>\n"
        "</div></body></html>"
    )


def write_html(html, path):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(html)
    return p


def find_chrome():
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        p = shutil.which(name)
        if p:
            return p
    for p in (
        "/usr/bin/google-chrome",
        "/usr/bin/chromium",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
    ):
        if os.path.isfile(p) and os.access(p, os.X_OK):
            return p
    raise FileNotFoundError("未找到 google-chrome / chromium，请先安装 Chrome 或 Chromium")


def screenshot(html_path, png_path, window=(1800, 2070)):
    """无头 Chrome 截整页。window 与原 VENT-003.1 默认 1800x2070。"""
    html_path = Path(html_path).resolve()
    png_path = Path(png_path)
    png_path.parent.mkdir(parents=True, exist_ok=True)
    chrome = find_chrome()
    ww, hh = window
    r = subprocess.run(
        [chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
         f"--screenshot={str(png_path)}", f"--window-size={ww},{hh}", html_path.as_uri()],
        check=False, capture_output=True,
    )
    if r.returncode != 0 or not png_path.is_file() or png_path.stat().st_size == 0:
        err = (r.stderr or r.stdout or b"").decode("utf-8", "replace")[-500:]
        raise RuntimeError(f"Chrome 截图失败 rc={r.returncode}: {err}")
    return png_path


def render(svg, meta, key_figures, out_html, out_png=True, window=None, css_text=None, embed_fonts=True):
    """写出单文件 HTML，并按需截 PNG。返回 (html_path, png_path|None)。"""
    html = wrap_html(svg, meta, key_figures, css_text=css_text, embed_fonts=embed_fonts)
    html_path = write_html(html, out_html)
    png_path = None
    if out_png:
        win = window or tuple(meta.get("chrome_window", [1800, 2070]))
        png_path = screenshot(html_path, Path(out_html).with_suffix(".png"), window=win)
    return html_path, png_path


def _pairs(key_figures):
    """接受 [[label, value], ...] 或 [{label, value}, ...]。"""
    out = []
    for item in key_figures or []:
        if isinstance(item, dict):
            out.append((item.get("label", ""), item.get("value", "")))
        else:
            out.append((item[0], item[1]))
    return out


def _esc(s):
    return (str(s)
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;"))
