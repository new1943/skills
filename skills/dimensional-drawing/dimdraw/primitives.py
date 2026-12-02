"""SVG 绘图原语与网格截面/轮廓辅助。线型、箭头、尺寸界线与原 VENT-003.1 出图脚本一致。"""
from __future__ import annotations

f1 = lambda v: f"{v:.1f}"

HATCH = "fill:url(#hw);stroke:#111;stroke-width:.8"
CUT = "fill:url(#hp);stroke:#111;stroke-width:1.1"
CUT2 = "fill:url(#hp2);stroke:#111;stroke-width:1.1"
BLK = "fill:#222;stroke:#111;stroke-width:.5"
EVA = "fill:#777;stroke:#111;stroke-width:.6"
PH = "fill:none;stroke:#8a8a8a;stroke-width:.9;stroke-dasharray:12 3 3 3"


def P(pts):
    return " L".join(f"{f1(x)},{f1(y)}" for x, y in pts)


def path(polys, T, cls="", style=""):
    d = "".join("M" + P([T(*p) for p in poly]) + " Z " for poly in polys)
    return f'<path d="{d}" class="{cls}" fill-rule="evenodd" style="{style}"/>'


def line(x1, y1, x2, y2, cls="thin", style=""):
    return f'<line x1="{f1(x1)}" y1="{f1(y1)}" x2="{f1(x2)}" y2="{f1(y2)}" class="{cls}" style="{style}"/>'


def text(x, y, s, cls="dt", anchor="middle", rot=None):
    t = f' transform="rotate({rot} {f1(x)} {f1(y)})"' if rot is not None else ""
    return f'<text x="{f1(x)}" y="{f1(y)}" class="{cls}" text-anchor="{anchor}"{t}>{s}</text>'


def arrow2(x1, y1, x2, y2):
    return f'<line x1="{f1(x1)}" y1="{f1(y1)}" x2="{f1(x2)}" y2="{f1(y2)}" class="dl" marker-start="url(#ar)" marker-end="url(#ar)"/>'


def dimH(xa, xb, y, ya, yb, label, tdy=-5, tdx=0, anchor="middle"):
    """水平尺寸：svg x 从 xa 到 xb，尺寸线在 svg y；ya/yb 是被测特征的 svg y（尺寸界线起点）。"""
    s = [line(xa, ya, xa, y + (4 if y > ya else -4), "ext"), line(xb, yb, xb, y + (4 if y > yb else -4), "ext")]
    if abs(xb - xa) < 26:
        s += [line(min(xa, xb) - 16, y, max(xa, xb) + 16, y, "dl"),
              f'<line x1="{f1(min(xa,xb)-14)}" y1="{f1(y)}" x2="{f1(min(xa,xb))}" y2="{f1(y)}" class="dl" marker-end="url(#ar)"/>',
              f'<line x1="{f1(max(xa,xb)+14)}" y1="{f1(y)}" x2="{f1(max(xa,xb))}" y2="{f1(y)}" class="dl" marker-end="url(#ar)"/>']
    else:
        s.append(arrow2(xa, y, xb, y))
    s.append(text((xa + xb) / 2 + tdx, y + tdy, label, "dt", anchor))
    return "".join(s)


def dimV(ya, yb, x, xa, xb, label, side="r", tdy=4, tdx=0):
    """竖直尺寸：svg y 从 ya 到 yb，尺寸线在 svg x；xa/xb 是被测特征的 svg x。"""
    s = [line(xa, ya, x + (4 if x > xa else -4), ya, "ext"), line(xb, yb, x + (4 if x > xb else -4), yb, "ext")]
    if abs(yb - ya) < 22:
        s += [line(x, min(ya, yb) - 15, x, max(ya, yb) + 15, "dl"),
              f'<line x1="{f1(x)}" y1="{f1(min(ya,yb)-13)}" x2="{f1(x)}" y2="{f1(min(ya,yb))}" class="dl" marker-end="url(#ar)"/>',
              f'<line x1="{f1(x)}" y1="{f1(max(ya,yb)+13)}" x2="{f1(x)}" y2="{f1(max(ya,yb))}" class="dl" marker-end="url(#ar)"/>']
    else:
        s.append(arrow2(x, ya, x, yb))
    if side == "r":
        s.append(text(x + 5 + tdx, (ya + yb) / 2 + tdy, label, "dt", "start"))
    else:
        s.append(text(x - 5 + tdx, (ya + yb) / 2 + tdy, label, "dt", "end"))
    return "".join(s)


def callout(px, py, ex, ey, label, anchor="start"):
    sh = 14 if anchor == "start" else -14
    return (f'<circle cx="{f1(px)}" cy="{f1(py)}" r="1.8" class="dot"/>' + line(px, py, ex, ey, "lead")
            + line(ex, ey, ex + sh, ey, "lead")
            + text(ex + sh + (3 if sh > 0 else -3), ey + 4, label, "nt", anchor))


def vtitle(x, y, t, sub):
    return text(x, y, t, "vt", "start") + text(x, y + 15, sub, "sl", "start")


def rect(x0, y0, x1, y1, T, cls="", style=""):
    return path([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]], T, cls, style)


def sect(m, normal, origin, axes):
    """用平面剖切网格，返回 axes 两个坐标组成的折线列表（模型毫米）。"""
    s = m.section(plane_origin=origin, plane_normal=normal)
    return [] if s is None else [e[:, axes] for e in s.discrete]


def silhouette(m, axes):
    """把三角网格投影到 axes 两个坐标上，做二维并集，返回外轮廓+内孔折线。"""
    from shapely.geometry import Polygon, MultiPolygon
    from shapely.ops import unary_union
    tri = m.triangles[:, :, axes]
    polys = [Polygon(t) for t in tri if abs(Polygon(t).area) > 1e-6]
    u = unary_union([p.buffer(0.02) for p in polys]).buffer(-0.02)
    geoms = u.geoms if isinstance(u, MultiPolygon) else [u]
    res = []
    for g in geoms:
        res.append(list(g.exterior.coords))
        for r in g.interiors:
            res.append(list(r.coords))
    return res


def svg_defs():
    """箭头与剖面填充，与原 VENT-003.1 一致。"""
    return (
        '<defs><marker id="ar" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M0,1.5 L10,5 L0,8.5 Z" class="arrow"/></marker>'
        '<pattern id="hp" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        '<line x1="0" y1="0" x2="0" y2="6" class="hs"/></pattern>'
        '<pattern id="hp2" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">'
        '<line x1="0" y1="0" x2="0" y2="6" class="hs"/></pattern>'
        '<pattern id="hw" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">'
        '<line x1="0" y1="0" x2="0" y2="9" style="stroke:#a0a0a0;stroke-width:.7"/></pattern></defs>'
    )
