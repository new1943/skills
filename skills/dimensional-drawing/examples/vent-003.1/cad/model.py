"""
Cabinet-top exhaust adapter v3.1 — 350x65 hole, two TL-C12C fans, split top cap (L/R, dovetail + glue at the centre line) + 2 identical ducts.

COORDINATE SYSTEM (mm, all parts modelled in assembly position):
  x : along the 350 mm hole, x = 0 at the hole centre (= centre line between the two halves).
  y : y = 0 at the BACK-PANEL INNER FACE (= hole's 350 long edge, flush, gap 0), +y into the cabinet.
      Back panel occupies y = -18 ... 0. Its top end face is flush with the top-board top surface (butt joint).
  z : z = 0 at the top-board TOP SURFACE (= back-panel top end face), +z up. Board underside z = -18.
Sources: U = user, O = official Thermalright TL-C12C page, A = assumption [TBD, verify], D = design choice.
"""
import math
import build123d as bd

# ---------------- parameters ----------------
# cabinet (U)
HOLE_L, HOLE_W = 350.0, 65.0        # U: through-cut, long edge flush with back-panel inner face
BOARD_T = 18.0                      # U
BACK_T = 18.0                       # U: back panel; top end face flush with board top (U: 平齐对接)
HEADROOM = 200.0                    # U: "大概 20cm" below the top board
HOLE_R = None                       # [TBD] hole corner radius; modelled as sharp, insert corner R1 below
# fan TL-C12C (O) + assumptions (A)
FAN = 120.0; FAN_H = 25.0           # O: 120x120x25, 120 g
FAN_PITCH = 105.0                   # A: hole pitch (not on the official sheet)
FAN_BORE = 116.0                    # A: port diameter
FAN_PAD = 2.0                       # A: anti-vibration pad
FAN_CLEAR_BACK = 5.0                # D: fan frame to back-panel inner face
# top cap (D)
FL_T = 2.8
FL_BACK = 8.0                       # back-side overhang onto the back-panel end face (18 wide), leaves 10
FL_OTHER = 9.0                      # end + interior side overhang
FL_R = 4.0                          # outer flange corner radius (outer ends only)
GASKET_T, GASKET_W, GASKET_C = 3.0, 5.0, 1.5   # A: EVA strip 5x3, compressed to 1.5
GASKET_GROOVE = 0.5                 # locating groove in flange underside
GASKET_IN = 0.5                     # strip inner edge to hole edge
GROOVE_W = 5.2
INS_CLEAR = 0.35                    # insert to hole, free sides
WALL = 2.2                          # insert wall
INS_R = 1.0                         # insert outer corner radius ([TBD] hole corner R must be <= this)
IN_R = 0.6                          # throat corner radius
EXT = 11.0                          # insert extension below board
CAP_IN_CHAMFER = 0.8
# centre-line DOVETAIL + GLUE joint (D)  [v3.1: replaces the v3 8 mm lap]
SEAM = 0.2                          # gap between the L and R end faces at x = 0 (glue line), +/-0.1 each
DT_N = 2                            # number of dovetails, symmetric about the web centre line
DT_PITCH = 24.0                     # y distance between the two dovetails
DT_NECK = 10.0                      # tab width at its root (R end face)
DT_LEN = 3.5                        # tab length from the R end face into L
DT_FLANK = 65.0                     # flank angle to the joint plane (x = const); = 25 deg off the pull axis x
DT_CLR = 0.2                        # glue clearance per side (normal to flank), also tip and floor
DT_FLOOR = 1.0                      # slot floor thickness (closed bottom), z 1.0 ... 2.0
# duct / sleeve (D)
SOCK_CLEAR = 0.25
SOCK_WALL = 3.0                     # ends + interior side
SOCK_WALL_BACK = 2.0                # back side
DUCT_BACK_Y = 0.8                   # duct outer back face (straight wall)
DUCT_CENTER_GAP = 1.0               # gap between the two duct sleeves at x = 0
SOCK_GAP_TOP = 0.3
STOP_T = 2.0
SOCK_R = 4.0                        # sleeve outer corner radius
RING_RAD, RING_AX, RING_COMP = 1.5, 2.0, 0.4
GROOVE_AX = 2.3; GROOVE_FROM_TOP = 1.5
# lock screws (D): 2 per duct, horizontal along -y from the cabinet-interior side
SCREW_DX = 70.0                     # +/- from duct centre
SCREW_Z_FROM_END = 3.5
INSERT_HOLE_D, INSERT_HOLE_L = 4.0, 5.0      # M3x4x5 heat-set (L4, OD5) pocket
BOSS_IN, BOSS_W, BOSS_H = 3.2, 10.0, 8.0     # cap inner boss
SC_HOLE, SC_CB_D, SC_CB_DEPTH = 3.4, 6.2, 2.5
SBOSS_OUT, SBOSS_W = 4.0, 12.0
# transition (D)
LOFT_H = 84.0                       # S-curve section (diagram 63 -> 84, see README: interior-side overhang)
NECK_H = 2.0
S_RAMP_X = 0.35                     # S-curve end-ramp fraction, x walls
S_RAMP_Y = 0.25                     # interior (front) wall
BLEND_BACK_H = 8.0                  # back outer 0.8 -> 5 over the last 8 mm
PLATE_T = 4.0; PLATE_R = 6.0; FAN_HOLE = 4.3
Z_STEP = 1.5
# grille (D, optional)
GR_CLEAR = 0.2; GR_DEPTH = 6.0; GR_FRAME = 1.2; GR_HEX_AF = 9.0; GR_HEX_WALL = 0.8; GR_HC_T = 2.4
GR_PAD_PROTRUDE = 1.5; GR_PAD_H = 2.0; GR_BUMP = 0.3

# ---------------- derived ----------------
HALF = HOLE_L / 2                                    # 175
INS_X_END = HALF - INS_CLEAR                         # 174.65
INS_X_MID = DUCT_CENTER_GAP / 2 + SOCK_WALL + SOCK_CLEAR   # 3.75
DUCT_CX = (INS_X_END + INS_X_MID) / 2                # 89.2  (fan + duct centre, |x|)
INS_A = (INS_X_END - INS_X_MID) / 2                  # 85.45 insert outer half-length
IN_A = INS_A - WALL                                  # 83.25 throat half-length
INS_Y0_BOARD = INS_CLEAR                             # 0.35
INS_Y0_EXT = DUCT_BACK_Y + SOCK_WALL_BACK + SOCK_CLEAR   # 3.05
INS_Y1 = HOLE_W - INS_CLEAR                          # 64.65
IN_Y0 = INS_Y0_EXT + WALL                            # 5.25 (throat back, uniform)
IN_Y1 = INS_Y1 - WALL                                # 62.45
SK_A = INS_A + SOCK_CLEAR; SKO_A = SK_A + SOCK_WALL  # 85.7 / 88.7
SK_Y0 = INS_Y0_EXT - SOCK_CLEAR; SKO_Y0 = DUCT_BACK_Y  # 2.8 / 0.8
SK_Y1 = INS_Y1 + SOCK_CLEAR; SKO_Y1 = SK_Y1 + SOCK_WALL  # 64.9 / 67.9
FAN_CY = FAN / 2 + FAN_CLEAR_BACK                    # 65
FAN_Y0, FAN_Y1 = FAN_CY - FAN / 2, FAN_CY + FAN / 2  # 5 / 125
HOLE_CY = HOLE_W / 2                                 # 32.5
FAN_OFFSET = FAN_CY - HOLE_CY                        # 32.5
R_PORT = FAN_BORE / 2
Z_FL_BOT = GASKET_C - GASKET_GROOVE                  # 1.0
Z_FL_TOP = Z_FL_BOT + FL_T                           # 3.8
Z_SLOT_FLOOR = Z_FL_BOT + DT_FLOOR                   # 2.0 top of the slot floor
Z_TAB_BOT = Z_SLOT_FLOOR + DT_CLR                    # 2.2 underside of the male tab (tab top flush with the flange top)
Z_EXT_END = -BOARD_T - EXT                           # -29
Z_SOCK_TOP = -BOARD_T - SOCK_GAP_TOP                 # -18.3
OVERLAP = Z_SOCK_TOP - Z_EXT_END                     # 10.7
Z_SCREW = Z_EXT_END + SCREW_Z_FROM_END               # -25.5
Z_LOFT_TOP = Z_EXT_END - STOP_T                      # -31
Z_LOFT_BOT = Z_LOFT_TOP - LOFT_H
Z_PLATE_TOP = Z_LOFT_BOT - NECK_H
Z_PLATE_BOT = Z_PLATE_TOP - PLATE_T
Z_FAN_TOP = Z_PLATE_BOT - FAN_PAD
Z_FAN_BOT = Z_FAN_TOP - FAN_H
BELOW_BOARD = -BOARD_T - Z_FAN_BOT
GR_DEPTH_R = RING_RAD - RING_COMP - SOCK_CLEAR       # 0.85 groove depth into sleeve wall
Z_GROOVE_TOP = Z_SOCK_TOP - GROOVE_FROM_TOP
Z_GROOVE_BOT = Z_GROOVE_TOP - GROOVE_AX
FL_Y0, FL_Y1 = -FL_BACK, HOLE_W + FL_OTHER           # -8 / 74
FL_X_END = HALF + FL_OTHER                           # 184
# EVA loop (one loop round the whole 350 hole, z 0 ... 1.5 compressed)
EVA_BACK = (-GASKET_IN - GASKET_W, -GASKET_IN)                     # y -5.5 ... -0.5 (on back-panel end face)
EVA_FRONT = (HOLE_W + GASKET_IN, HOLE_W + GASKET_IN + GASKET_W)    # 65.5 ... 70.5
EVA_END = (HALF + GASKET_IN, HALF + GASKET_IN + GASKET_W)          # |x| 175.5 ... 180.5 (crosses seam y = 0)

# ---------------- helpers ----------------
def s_curve(t, f):
    """C1 S-curve 0->1, vertical tangents at both ends (cosine ramps of fraction f). Max slope = 1/(1-f)."""
    t = min(1.0, max(0.0, t)); f = min(0.5, max(1e-6, f)); m = 1 / (1 - f)
    if t <= f:
        return m * (t / 2 - f / (2 * math.pi) * math.sin(math.pi * t / f))
    if t >= 1 - f:
        u = 1 - t; return 1 - m * (u / 2 - f / (2 * math.pi) * math.sin(math.pi * u / f))
    return m * (f / 2 + (t - f))

def smooth(t):
    t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)

NSEG = dict(e=8, arc=14, long=44, short=18)

def rr_pts(x0, x1, y0, y1, r, z, cx=0.0):
    """Rounded rectangle polygon with a FIXED number of points per segment (stable loft correspondence)."""
    r = max(0.05, min(r, (x1 - x0) / 2 - 0.5, (y1 - y0) / 2 - 0.5))
    ym = (y0 + y1) / 2; pts = []
    def lin(p, q, n):
        for i in range(n):
            f = i / n; pts.append((cx + p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, z))
    def arc(c, a0, n):
        for i in range(n):
            a = math.radians(a0 + 90 * i / n); pts.append((cx + c[0] + r * math.cos(a), c[1] + r * math.sin(a), z))
    lin((x1, ym), (x1, y1 - r), NSEG["e"]); arc((x1 - r, y1 - r), 0, NSEG["arc"])
    lin((x1 - r, y1), (x0 + r, y1), NSEG["long"]); arc((x0 + r, y1 - r), 90, NSEG["arc"])
    lin((x0, y1 - r), (x0, y0 + r), NSEG["short"]); arc((x0 + r, y0 + r), 180, NSEG["arc"])
    lin((x0 + r, y0), (x1 - r, y0), NSEG["long"]); arc((x1 - r, y0 + r), 270, NSEG["arc"])
    lin((x1, y0 + r), (x1, ym), NSEG["e"])
    return pts

def rr_area(x0, x1, y0, y1, r):
    return (x1 - x0) * (y1 - y0) - (4 - math.pi) * r * r

def wire(pts):
    return bd.Wire.make_polygon([bd.Vector(*p) for p in pts], close=True)

def loft(secs):
    return bd.Solid.make_loft([wire(p) for p in secs], ruled=True)

def box(x0, x1, y0, y1, z0, z1):
    return bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * bd.Box(x1 - x0, y1 - y0, z1 - z0)

def rr_prism(x0, x1, y0, y1, r, z0, z1):
    sk = bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * bd.RectangleRounded(x1 - x0, y1 - y0, max(0.05, min(r, (x1 - x0) / 2 - 0.01, (y1 - y0) / 2 - 0.01)))
    return bd.extrude(sk, amount=z1 - z0)

def yz_prism(poly_yz, x0, x1):
    w = bd.Wire.make_polygon([bd.Vector(x0, y, z) for y, z in poly_yz], close=True)
    return bd.extrude(bd.Face(w), amount=x1 - x0, dir=(1, 0, 0))

def xz_prism(poly_xz, y0, y1):
    w = bd.Wire.make_polygon([bd.Vector(x, y0, z) for x, z in poly_xz], close=True)
    return bd.extrude(bd.Face(w), amount=y1 - y0, dir=(0, 1, 0))

def cyl_y(y0, y1, x, z, d):
    return bd.Pos(x, (y0 + y1) / 2, z) * bd.Cylinder(d / 2, abs(y1 - y0), rotation=(90, 0, 0))

def cyl_x(x0, x1, y, z, d):
    return bd.Pos((x0 + x1) / 2, y, z) * bd.Cylinder(d / 2, abs(x1 - x0), rotation=(0, 90, 0))

# ---------------- duct sections (local x: duct centre = 0) ----------------
def sec_inner(t):
    sx = s_curve(t, S_RAMP_X); sy = s_curve(t, S_RAMP_Y); sm = smooth(t)
    a = IN_A + (R_PORT - IN_A) * sx
    # back inner: 5.25 (= throat) -> thins to the 2.2 wall (y 3.0) in the first 12 mm -> 7 (port) over the last 14 mm
    tb0, tb1 = 12.0 / LOFT_H, 1 - 14.0 / LOFT_H
    yb_mid = DUCT_BACK_Y + WALL
    if t <= tb0:
        y0 = IN_Y0 + (yb_mid - IN_Y0) * s_curve(t / tb0, 0.3)
    elif t < tb1:
        y0 = yb_mid
    else:
        y0 = yb_mid + ((FAN_CY - R_PORT) - yb_mid) * s_curve((t - tb1) / (1 - tb1), 0.3)
    y1 = IN_Y1 + ((FAN_CY + R_PORT) - IN_Y1) * sy            # 62.45 -> 123
    r = IN_R + (R_PORT - 0.5 - IN_R) * smooth(max(0.0, (t - 0.05) / 0.95))
    return -a, a, y0, y1, r

def sec_outer(t):
    sx = s_curve(t, S_RAMP_X); sy = s_curve(t, S_RAMP_Y)
    a = SKO_A + (FAN / 2 - SKO_A) * sx                       # 88.7 -> 60
    y1 = SKO_Y1 + (FAN_Y1 - SKO_Y1) * sy                     # 67.9 -> 125
    tb = BLEND_BACK_H / LOFT_H
    y0 = DUCT_BACK_Y if t < 1 - tb else DUCT_BACK_Y + (FAN_Y0 - DUCT_BACK_Y) * s_curve((t - (1 - tb)) / tb, 0.3)
    _, _, iy0, iy1, ir = sec_inner(t)
    r = SOCK_R + (FAN / 2 - 0.5 - SOCK_R) * smooth(max(0.0, (t - 0.05) / 0.95))
    return -a, a, y0, y1, r

def t_of_z(z):
    return min(1.0, max(0.0, (Z_LOFT_TOP - z) / LOFT_H))

def loft_zs():
    n = int(round(LOFT_H / Z_STEP))
    return [Z_LOFT_TOP - LOFT_H * i / n for i in range(n + 1)]

def make_duct_local():
    """Duct + fan plate, centred on its own fan axis (x = 0). Symmetric in x -> one STL for both sides."""
    zs = loft_zs()
    o0 = (-SKO_A, SKO_A, SKO_Y0, SKO_Y1, SOCK_R)
    outer = [rr_pts(*o0, Z_SOCK_TOP), rr_pts(*o0, Z_LOFT_TOP)]
    outer += [rr_pts(*sec_outer(t_of_z(z)), z) for z in zs[1:]]
    outer.append(rr_pts(*sec_outer(1.0), Z_PLATE_TOP - 0.6))
    part = loft(outer)
    part += rr_prism(-FAN / 2, FAN / 2, FAN_Y0, FAN_Y1, PLATE_R, Z_PLATE_BOT, Z_PLATE_TOP)
    # front (interior-side) screw bosses, 45 deg chamfer under
    for sx in (-1, 1):
        xc = sx * SCREW_DX
        poly = [(SKO_Y1 - 0.4, Z_SOCK_TOP), (SKO_Y1 + SBOSS_OUT, Z_SOCK_TOP), (SKO_Y1 + SBOSS_OUT, Z_SCREW - 4.5),
                (SKO_Y1 - 0.4, Z_SCREW - 4.5 - SBOSS_OUT - 0.4)]
        part += yz_prism(poly, xc - SBOSS_W / 2, xc + SBOSS_W / 2)
    # inner void
    i0 = (-IN_A, IN_A, IN_Y0, IN_Y1, IN_R)
    inner = [rr_pts(*i0, Z_EXT_END + 0.5), rr_pts(*i0, Z_LOFT_TOP)]
    inner += [rr_pts(*sec_inner(t_of_z(z)), z) for z in zs[1:]]
    inner.append(rr_pts(*sec_inner(1.0), Z_PLATE_BOT - 1.0))
    part -= loft(inner)
    # socket cavity + TPU groove
    part -= rr_prism(-SK_A, SK_A, SK_Y0, SK_Y1, INS_R + SOCK_CLEAR, Z_EXT_END, Z_SOCK_TOP + 1)
    g = GR_DEPTH_R
    part -= rr_prism(-SK_A - g, SK_A + g, SK_Y0 - g, SK_Y1 + g, INS_R + SOCK_CLEAR + g, Z_GROOVE_BOT, Z_GROOVE_TOP)
    # screw holes + counterbores (along -y)
    for sx in (-1, 1):
        xc = sx * SCREW_DX
        part -= cyl_y(SKO_Y1 + SBOSS_OUT + 1, SK_Y1 - 0.5, xc, Z_SCREW, SC_HOLE)
        part -= cyl_y(SKO_Y1 + SBOSS_OUT + 1, SKO_Y1 + SBOSS_OUT - SC_CB_DEPTH, xc, Z_SCREW, SC_CB_D)
    for dx in (-FAN_PITCH / 2, FAN_PITCH / 2):
        for dy in (-FAN_PITCH / 2, FAN_PITCH / 2):
            part -= bd.Pos(dx, FAN_CY + dy, (Z_PLATE_BOT + Z_PLATE_TOP) / 2) * bd.Cylinder(FAN_HOLE / 2, PLATE_T + 2)
    return part

def make_duct(side):
    return bd.Pos(side * DUCT_CX, 0, 0) * make_duct_local()

# ---------------- top cap halves ----------------
def make_cap_local(kind="blank"):
    """Cap half blank in local x (duct centre = 0), built as the LEFT half; the centre-line end is at local +x.
    The flange ends square at x = -SEAM/2 (global); the dovetail slot / tab are added in make_cap()."""
    xe = -(FL_X_END - DUCT_CX)            # local x of the flange outer end (-94.8)
    xm = DUCT_CX                          # local x of the centre line (x = 0)
    x_step = xm - SEAM / 2                # flange end face
    fl = rr_prism(xe, x_step + FL_R * 2, FL_Y0, FL_Y1, FL_R, Z_FL_BOT, Z_FL_TOP)   # rounded at the outer end
    fl = fl - box(x_step, x_step + FL_R * 2 + 1, FL_Y0 - 1, FL_Y1 + 1, Z_FL_BOT - 1, Z_FL_TOP + 1)
    # insert: board part (back face y 0.35) + extension (back face stepped to y 3.05)
    ins = rr_prism(-INS_A, INS_A, INS_Y0_BOARD, INS_Y1, INS_R, -BOARD_T, Z_FL_BOT + 0.01)
    ins += rr_prism(-INS_A, INS_A, INS_Y0_EXT, INS_Y1, INS_R, Z_EXT_END, -BOARD_T + 0.01)
    part = fl + ins
    part -= rr_prism(-IN_A, IN_A, IN_Y0, IN_Y1, IN_R, Z_EXT_END - 1, Z_FL_TOP + 1)
    c = CAP_IN_CHAMFER
    part -= loft([rr_pts(-IN_A - c - 0.3, IN_A + c + 0.3, IN_Y0 - c - 0.3, IN_Y1 + c + 0.3, IN_R + c + 0.3, Z_EXT_END - 0.3),
                  rr_pts(-IN_A - c, IN_A + c, IN_Y0 - c, IN_Y1 + c, IN_R + c, Z_EXT_END),
                  rr_pts(-IN_A + 0.01, IN_A - 0.01, IN_Y0 + 0.01, IN_Y1 - 0.01, IN_R, Z_EXT_END + c + 0.01)])
    # EVA locating grooves (flange underside), local frame; they run to the seam, the EVA strip itself is continuous across it
    gx_end = -(HALF + GASKET_IN + GASKET_W + (GROOVE_W - GASKET_W) / 2) + DUCT_CX
    gx_end_in = -(HALF + GASKET_IN - (GROOVE_W - GASKET_W) / 2) + DUCT_CX
    d = (GROOVE_W - GASKET_W) / 2
    zg0, zg1 = Z_FL_BOT - 0.01, Z_FL_BOT + GASKET_GROOVE
    xm_g = xm + 0.5
    grooves = [box(gx_end, xm_g, EVA_BACK[0] - d, EVA_BACK[1] + d, zg0, zg1),
               box(gx_end, xm_g, EVA_FRONT[0] - d, EVA_FRONT[1] + d, zg0, zg1),
               box(gx_end, gx_end_in, EVA_BACK[0] - d, EVA_FRONT[1] + d, zg0, zg1)]
    for g in grooves:
        part -= g
    # heat-set bosses on the interior-side wall (inside), 45 deg taper toward the flange
    for sx in (-1, 1):
        xc = sx * SCREW_DX
        poly = [(IN_Y1 + 0.2, Z_EXT_END), (IN_Y1 - BOSS_IN, Z_EXT_END), (IN_Y1 - BOSS_IN, Z_EXT_END + BOSS_H),
                (IN_Y1 + 0.2, Z_EXT_END + BOSS_H + BOSS_IN + 0.2)]
        part += yz_prism(poly, xc - BOSS_W / 2, xc + BOSS_W / 2)
        part -= cyl_y(INS_Y1 + 0.5, INS_Y1 - INSERT_HOLE_L, xc, Z_SCREW, INSERT_HOLE_D)
    # grille pads on both short-end inner walls
    for sx in (-1, 1):
        xw = sx * IN_A; xb = sx * (IN_A - GR_PAD_PROTRUDE)
        part += box(min(xw, xb) - (0.2 if sx < 0 else 0), max(xw, xb) + (0.2 if sx > 0 else 0),
                    (IN_Y0 + IN_Y1) / 2 - 5, (IN_Y0 + IN_Y1) / 2 + 5, Z_FL_TOP - GR_DEPTH - GR_PAD_H, Z_FL_TOP - GR_DEPTH)
    return part

# ---- dovetail geometry (global coordinates, plan view x-y; slide direction = z) ----
DT_YC = [(IN_Y0 + IN_Y1) / 2 + (i - (DT_N - 1) / 2) * DT_PITCH for i in range(DT_N)]   # web centre 33.85 -> 21.85 / 45.85
DT_HALF_ANGLE = 90.0 - DT_FLANK                      # flank to the pull axis (x), 25 deg
DT_GROW = DT_LEN * math.tan(math.radians(DT_HALF_ANGLE))   # head half-width growth over the tab length

def dt_tab_poly(yc, over=0.0):
    """Male tab outline (plan), root on R's end face x = +SEAM/2, pointing to -x. 'over' = intentional oversize (mitre offset)."""
    from shapely.geometry import Polygon
    xr = SEAM / 2; xt = xr - DT_LEN; n = DT_NECK / 2
    p = Polygon([(xr + 0.5, yc - n), (xr, yc - n), (xt, yc - n - DT_GROW), (xt, yc + n + DT_GROW), (xr, yc + n), (xr + 0.5, yc + n)])
    return p.buffer(over, join_style=2, mitre_limit=10) if over else p

def dt_slot_poly(yc):
    """Slot outline in L: tab outline offset by DT_CLR on every side; root end extended past the seam (air)."""
    from shapely.geometry import Polygon
    xr = SEAM / 2; xt = xr - DT_LEN; n = DT_NECK / 2; t = math.tan(math.radians(DT_HALF_ANGLE))
    p = Polygon([(xr + 0.5, yc - n + 0.5 * t), (xt, yc - n - DT_GROW), (xt, yc + n + DT_GROW), (xr + 0.5, yc + n - 0.5 * t)])
    return p.buffer(DT_CLR, join_style=2, mitre_limit=10)

def poly_prism(poly, z0, z1):
    w = bd.Wire.make_polygon([bd.Vector(x, y, z0) for x, y in list(poly.exterior.coords)[:-1]], close=True)
    return bd.extrude(bd.Face(w), amount=z1 - z0, dir=(0, 0, 1))

def make_tab(yc, over=0.0):
    """Male dovetail tab of R (global). Underside z = Z_TAB_BOT, top flush with the flange top. Overlaps 0.5 into R's body."""
    return poly_prism(dt_tab_poly(yc, over), Z_TAB_BOT - over, Z_FL_TOP)

def make_slot(yc):
    """Blind slot cutter of L (global): from the slot floor (z = Z_SLOT_FLOOR) up through the flange top."""
    return poly_prism(dt_slot_poly(yc), Z_SLOT_FLOOR, Z_FL_TOP + 1)

def make_cap(side, tab_over=0.0):
    blank = bd.Pos(-DUCT_CX, 0, 0) * make_cap_local()
    if side < 0:
        for yc in DT_YC:
            blank -= make_slot(yc)
        return blank
    r = bd.mirror(blank, about=bd.Plane.YZ)
    for yc in DT_YC:
        r += make_tab(yc, tab_over)
    return r

# ---------------- seals ----------------
def make_ring(side):
    zc = (Z_GROOVE_TOP + Z_GROOVE_BOT) / 2; g = GR_DEPTH_R
    o = rr_prism(-SK_A - g, SK_A + g, SK_Y0 - g, SK_Y1 + g, INS_R + SOCK_CLEAR + g, zc - RING_AX / 2, zc + RING_AX / 2)
    i = rr_prism(-SK_A - g + RING_RAD, SK_A + g - RING_RAD, SK_Y0 - g + RING_RAD, SK_Y1 + g - RING_RAD, 0.5, zc - RING_AX, zc + RING_AX)
    return bd.Pos(side * DUCT_CX, 0, 0) * (o - i)

def make_eva():
    """EVA loop, compressed (z 0 ... 1.5); three runs + two end runs; continuous across x = 0."""
    x1 = EVA_END[1]
    s = box(-x1, x1, EVA_BACK[0], EVA_BACK[1], 0, GASKET_C)
    s += box(-x1, x1, EVA_FRONT[0], EVA_FRONT[1], 0, GASKET_C)
    for sx in (-1, 1):
        s += box(*sorted((sx * EVA_END[0], sx * EVA_END[1])), EVA_BACK[0], EVA_FRONT[1], 0, GASKET_C)
    return s

# ---------------- grille ----------------
def make_grille(side):
    x0, x1 = -IN_A + GR_CLEAR, IN_A - GR_CLEAR
    y0, y1 = IN_Y0 + GR_CLEAR, IN_Y1 - GR_CLEAR
    z1 = Z_FL_TOP; z0 = z1 - GR_DEPTH
    frame = rr_prism(x0, x1, y0, y1, 0.5, z0, z1) - rr_prism(x0 + GR_FRAME, x1 - GR_FRAME, y0 + GR_FRAME, y1 - GR_FRAME, 0.3, z0 - 1, z1 + 1)
    cell_r = GR_HEX_AF / math.sqrt(3); p = GR_HEX_AF + GR_HEX_WALL
    ia, ib = (x1 - x0) / 2 - GR_FRAME + 0.1, (y1 - y0) / 2 - GR_FRAME + 0.1
    cy = (y0 + y1) / 2; cells = []
    for j in range(-int(ib / (p * 0.866)) - 2, int(ib / (p * 0.866)) + 3):
        for i in range(-int(ia / p) - 2, int(ia / p) + 3):
            cells.append((i * p + (p / 2 if j % 2 else 0), j * p * math.sqrt(3) / 2))
    with bd.BuildSketch() as sk:
        bd.Rectangle(2 * ia, 2 * ib)
        with bd.Locations(*cells):
            bd.RegularPolygon(cell_r, 6, rotation=30, mode=bd.Mode.SUBTRACT)
    hc = bd.Pos(0, cy, z1 - GR_HC_T) * bd.extrude(sk.sketch, amount=GR_HC_T)
    g = frame + hc
    for s in (1, -1):                          # friction bumps on the long sides (0.1 interference)
        for xx in (-55, 55):
            yy = y1 if s > 0 else y0
            g += box(xx - 3, xx + 3, yy - (0 if s > 0 else GR_BUMP), yy + (GR_BUMP if s > 0 else 0), z1 - 3.5, z1 - 0.8)
    return bd.Pos(side * DUCT_CX, 0, 0) * g

# ---------------- environment ----------------
def make_fan(side, dy=0.0):
    return box(side * DUCT_CX - FAN / 2, side * DUCT_CX + FAN / 2, FAN_Y0 + dy, FAN_Y1 + dy, Z_FAN_BOT, Z_FAN_TOP)

def make_board():
    return box(-260, 260, 0, 250, -BOARD_T, 0) - box(-HALF, HALF, 0 - 1, HOLE_W, -BOARD_T - 1, 1)

def make_back_panel():
    return box(-260, 260, -BACK_T, 0, -250, 0)

def build_all():
    return {
        "cap_L": make_cap(-1), "cap_R": make_cap(1),
        "duct_L": make_duct(-1), "duct_R": make_duct(1),
        "ring_L": make_ring(-1), "ring_R": make_ring(1),
        "grille_L": make_grille(-1), "grille_R": make_grille(1),
        "eva_loop": make_eva(),
    }
