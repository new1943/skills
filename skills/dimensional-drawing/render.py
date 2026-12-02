#!/usr/bin/env python3
"""把一份图纸 data.toml（外加可选的 views.py / model.py / 网格）渲染成单文件 HTML + PNG。

用法：
  python3 render.py \\
      examples/vent-003.1/data.toml --out examples/vent-003.1/out

尺寸只从 data.toml 里的字面量，或 {表达式} 对 model.py / 实测报告求值得到。
未定项必须在数据里写成 [TBD]，脚本不会补数。
"""
from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dimdraw.data import bind_context, import_model, load_drawing, load_report, resolve
from dimdraw.sheet import Sheet, render as emit


def _load_views(path: Path):
    spec = importlib.util.spec_from_file_location("_dimdraw_views", path)
    mod = importlib.util.module_from_spec(spec)
    # 让 views.py 能 import dimdraw
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    spec.loader.exec_module(mod)
    if not hasattr(mod, "draw_views"):
        raise TypeError(f"{path} 需要定义 draw_views(w, M, mesh, ctx=None)")
    return mod.draw_views


def _load_meshes(folder: Path, names):
    import trimesh
    mesh = {}
    for k in names:
        p = folder / f"{k}.stl"
        if not p.is_file():
            raise FileNotFoundError(f"缺装配网格: {p}")
        mesh[k] = trimesh.load(str(p))
    return mesh


def _rel(base: Path, p):
    if not p:
        return None
    q = Path(p)
    return q if q.is_absolute() else (base / q)


def build_and_render(data_path, out_dir=None, model_path=None, report_path=None,
                     mesh_dir=None, views_path=None, html_name=None, embed_fonts=True):
    data_path = Path(data_path).resolve()
    base = data_path.parent
    raw = load_drawing(data_path)
    paths = raw.get("paths", {})

    model_path = _rel(base, model_path or paths.get("model"))
    report_path = _rel(base, report_path or paths.get("report"))
    mesh_dir = _rel(base, mesh_dir or paths.get("meshes"))
    views_path = _rel(base, views_path or paths.get("views"))

    model = import_model(model_path) if model_path else None
    report = load_report(report_path) if report_path else None
    ctx = bind_context(model, report)
    data = resolve(raw, ctx)

    meta = dict(data["meta"])
    sheet_cfg = data.get("sheet", {})
    width = int(sheet_cfg.get("width", 1760))
    height = int(sheet_cfg.get("height", 1700))
    aria = sheet_cfg.get("aria") or meta.get("title_zh") or "dimensional drawing"

    mesh = None
    mesh_names = paths.get("mesh_names") or []
    if mesh_dir:
        if not mesh_names:
            mesh_names = sorted(p.stem for p in Path(mesh_dir).glob("*.stl"))
        mesh = _load_meshes(Path(mesh_dir), mesh_names)

    sheet = Sheet(width, height, aria=aria)
    if views_path:
        draw = _load_views(Path(views_path))
        draw(sheet.add, model, mesh if mesh is not None else {}, ctx)

    layout = data.get("layout", {})
    if "variables" in data and "variables" in layout:
        lo = layout["variables"]
        sheet.add_table(lo["x"], lo["y"], lo.get("title", "VARIABLES · 变量表"),
                        data["variables"], list(lo["col_widths"]))
    if "bom" in data and "bom" in layout:
        lo = layout["bom"]
        sheet.add_table(lo["x"], lo["y"], lo.get("title", "PARTS LIST · BOM"),
                        data["bom"], list(lo["col_widths"]))
    if "notes" in data and "notes" in layout:
        lo = layout["notes"]
        sheet.add_notes(lo["x"], lo["y"], lo.get("title", "NOTES · 待确认 [TBD]"),
                        data["notes"], width=lo.get("width", 650))

    svg = sheet.close_svg()
    out_dir = Path(out_dir) if out_dir else _rel(base, paths.get("out") or "out")
    out_dir.mkdir(parents=True, exist_ok=True)
    name = html_name or paths.get("html_name") or (meta.get("dwg_no", "drawing").lower().replace(" ", "-") + "-dimdraw.html")
    if not name.endswith(".html"):
        name += ".html"
    window = tuple(meta.get("chrome_window", [1800, 2070]))
    return emit(svg, meta, data.get("key_figures", []), out_dir / name,
                out_png=True, window=window, embed_fonts=embed_fonts)


def main(argv=None):
    p = argparse.ArgumentParser(description="渲染 Apple 风格尺寸图（HTML + PNG）")
    p.add_argument("data", help="图纸 data.toml 路径")
    p.add_argument("--out", help="输出目录（默认：数据文件旁的 out/ 或 data 里 paths.out）")
    p.add_argument("--model", help="覆盖 model.py 路径")
    p.add_argument("--report", help="覆盖实测报告 JSON 路径")
    p.add_argument("--meshes", help="覆盖装配网格目录")
    p.add_argument("--views", help="覆盖 views.py 路径")
    p.add_argument("--name", help="输出 HTML 文件名")
    p.add_argument("--no-fonts", action="store_true", help="不内嵌模板里的 Arimo @font-face")
    args = p.parse_args(argv)
    html, png = build_and_render(
        args.data, out_dir=args.out, model_path=args.model, report_path=args.report,
        mesh_dir=args.meshes, views_path=args.views, html_name=args.name,
        embed_fonts=not args.no_fonts,
    )
    print("written", html, png)


if __name__ == "__main__":
    main()
