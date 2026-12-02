"""V3.1 视图几何：平面 / 剖面 A–A / 正立面 / 爆炸 / 细节 5A–5D。

版式坐标与原 DWG VENT-003.1 一致。尺寸只从 model.py（及网格截面）读取，不在本文件里写死新数。
"""
from dimdraw.primitives import (
    f1, path, line, text, dimH, dimV, callout, vtitle, rect,
    sect, silhouette, HATCH, CUT, CUT2, BLK, EVA, PH,
)


def draw_views(w, M, mesh, ctx=None):
    """把五个视图画到已打开的 Sheet 上。w 是 Sheet.add；M 是 model 模块；mesh 是装配 STL 字典。
    ctx 提供实测报告字段（cl / OV 等），与 data.toml 插值共用同一套值。"""
    ctx = ctx or {}
    cl = ctx.get("cl")
    OV = ctx.get("OV")
    # ================= 1. PLAN =================
    sp = 1.85; PX, PY = 420, 150
    TP = lambda x, y: (PX + sp * x, PY + sp * y)
    w(vtitle(30, 44, "1 · PLAN · 俯视（柜外看下去）", "SCALE 1.85:1 · 背板在上 · 虚线 = 柜内部件（风扇 / 导流罩）"))
    w(rect(-205, -18, 205, 0, TP, "", HATCH)); w(text(*TP(-202, -10.5), "BACK PANEL 背板 18", "sl", "start"))
    w(rect(-205, 0, -184.5, 132, TP, "", 'fill:none;stroke:#bbb;stroke-width:.6'))
    for k in ("duct_L", "duct_R"):
        w(path(silhouette(mesh[k], [0, 1]), TP, "slot"))
    for s_ in (-1, 1):
        cx = s_ * M.DUCT_CX
        w(rect(cx - 60, 5, cx + 60, 125, TP, "", 'fill:none;stroke:#666;stroke-width:.8;stroke-dasharray:4 3'))
        c = TP(cx, M.FAN_CY); w(f'<circle cx="{f1(c[0])}" cy="{f1(c[1])}" r="{f1(58*sp)}" style="fill:none;stroke:#666;stroke-width:.8;stroke-dasharray:4 3"/>')
        w(line(*TP(cx, -2), *TP(cx, 132), "cl")); w(line(*TP(cx - 66, M.FAN_CY), *TP(cx + 66, M.FAN_CY), "cl"))
    for k in ("cap_L", "cap_R"):
        w(path(sect(mesh[k], [0, 0, 1], [0, 0, 3.5], [0, 1]), TP, "obj"))
    w(path([[(-175, 0), (175, 0), (175, 65), (-175, 65)]], TP, "", PH))
    for s_ in (-1, 1):
        for dx in (-M.SCREW_DX, M.SCREW_DX):
            x_ = s_ * M.DUCT_CX + dx; a = TP(x_, 66); b = TP(x_, 78); w(line(*a, *b, "cut"))
    w(text(*TP(-M.DUCT_CX - 70, 84), "M3", "sl")); w(text(*TP(-M.DUCT_CX + 70, 84), "M3", "sl"))
    w(line(*TP(0, -24), *TP(0, 136), "cl"))
    # dims
    y_top = TP(0, -8)[1]
    w(dimH(TP(-184, 0)[0], TP(184, 0)[0], TP(0, -40)[1], y_top - 3, y_top - 3, "L2 = 368（两半翻边总长）"))
    w(dimH(TP(-175, 0)[0], TP(175, 0)[0], TP(0, -30)[1], TP(0, 0)[1] - 3, TP(0, 0)[1] - 3, "L1 = 350（开孔）*"))
    w(dimH(TP(-M.DUCT_CX, 0)[0], TP(M.DUCT_CX, 0)[0], TP(0, 150)[1], TP(0, 125)[1] + 3, TP(0, 125)[1] + 3, "2 × 89.2 = 178.4（风扇中心距）", tdy=14))
    w(dimH(TP(-29.2, 0)[0], TP(29.2, 0)[0], TP(0, 138)[1], TP(0, 125)[1] + 3, TP(0, 125)[1] + 3, "G6 = 58.4", tdy=13))
    w(dimH(TP(-149.2, 0)[0], TP(-29.2, 0)[0], TP(0, 138)[1], TP(0, 125)[1] + 3, TP(0, 125)[1] + 3, "Z1 = 120", tdy=13))
    w(dimV(TP(0, -8)[1], TP(0, 0)[1], TP(196, 0)[0], TP(184, 0)[0] + 3, TP(175, 0)[0] + 3, "F2 = 8（落在背板端面，余 10）"))
    w(dimV(TP(0, 0)[1], TP(0, 65)[1], TP(196, 0)[0], TP(175, 0)[0] + 3, TP(175, 0)[0] + 3, "W1 = 65 *"))
    w(dimV(TP(0, 65)[1], TP(0, 74)[1], TP(196, 0)[0], TP(175, 65)[0] + 3, TP(184, 74)[0] + 3, "F3 = 9", tdy=10))
    w(dimV(TP(0, 0)[1], TP(0, 5)[1], TP(-196, 0)[0], TP(-149, 0)[0], TP(-149, 5)[0], "G4", side="l"))
    w(dimV(TP(0, 32.5)[1], TP(0, 65)[1], TP(-196, 0)[0], TP(-175, 32.5)[0], TP(-150, 65)[0], "O2", side="l"))
    w(callout(*TP(-2.2, M.DT_YC[0]), *TP(-60, 104), "DOVETAIL 燕尾 ×2（y = 21.85 / 45.85）· 胶合 · 接缝 0.2"))
    w(callout(*TP(-M.DUCT_CX + 52.5, M.FAN_CY + 52.5), *TP(-50, 118), "4×Ø4.3 · P1 105 *"))
    w(text(*TP(-M.DUCT_CX, 33), "CAP L 左顶盖（燕尾槽）", "sl")); w(text(*TP(M.DUCT_CX, 33), "CAP R 右顶盖（燕尾榫）", "sl"))

    # ================= 2. SECTION A-A =================
    ss = 2.3; AX, AY = 1125, 112
    TA = lambda y, z: (AX + ss * (y + 22), AY + ss * (8 - z))
    w(vtitle(1005, 44, f"2 · SECTION A–A · x = −{M.DUCT_CX}（左风扇中心）", "SCALE 2.3:1 · 背板在左 · 柜内在右"))
    w(rect(-18, -168, 0, 0, TA, "", HATCH)); w(rect(65, -18, 150, 0, TA, "", HATCH))
    w(rect(M.FAN_Y0, M.Z_FAN_BOT, M.FAN_Y1, M.Z_FAN_TOP, TA, "", 'fill:#f2f2f2;stroke:#777;stroke-width:.8;stroke-dasharray:6 3'))
    w(text(*TA(65, (M.Z_FAN_BOT + M.Z_FAN_TOP) / 2 - 1.5), "FAN · TL-C12C 120×120×25（假体）", "sl"))
    for k, st in (("duct_L", CUT), ("cap_L", CUT2), ("grille_L", CUT2)):
        w(path(sect(mesh[k], [1, 0, 0], [-M.DUCT_CX, 0, 0], [1, 2]), TA, "", st))
    w(path(sect(mesh["ring_L"], [1, 0, 0], [-M.DUCT_CX, 0, 0], [1, 2]), TA, "", BLK))
    w(path(sect(mesh["eva_loop"], [1, 0, 0], [-M.DUCT_CX, 0, 0], [1, 2]), TA, "", EVA))
    w(line(*TA(M.FAN_CY, M.Z_FAN_BOT - 6), *TA(M.FAN_CY, M.Z_PLATE_TOP + 6), "cl")); w(line(*TA(32.5, 10), *TA(32.5, -34), "cl"))
    xr = TA(150, 0)[0]
    w(dimV(TA(0, 0)[1], TA(0, -18)[1], xr + 16, xr + 2, xr + 2, "T1 = 18"))
    w(dimV(TA(0, -18)[1], TA(0, -29)[1], xr + 16, xr + 2, TA(66, -29)[0] + 3, "E1 = 11"))
    w(dimV(TA(0, M.Z_LOFT_TOP)[1], TA(0, M.Z_PLATE_TOP)[1], xr - 2, TA(126, M.Z_LOFT_TOP)[0], TA(126, M.Z_PLATE_TOP)[0] + 3, f"H1 = {M.LOFT_H + M.NECK_H:.0f}（S {M.LOFT_H:.0f} + 颈 2）"))
    w(dimV(TA(0, M.Z_PLATE_TOP)[1], TA(0, M.Z_PLATE_BOT)[1], xr - 2, TA(126, M.Z_PLATE_TOP)[0] + 3, TA(126, M.Z_PLATE_BOT)[0] + 3, "T4 = 4"))
    w(dimV(TA(0, -18)[1], TA(0, M.Z_FAN_BOT)[1], xr + 72, xr + 2, TA(126, M.Z_FAN_BOT)[0] + 3, f"H5 = {cl['lowest_point_below_board_underside']:.0f}"))
    w(dimH(TA(-18, 0)[0], TA(0, 0)[0], TA(0, 17)[1], TA(-18, 0)[1] - 3, TA(0, 0)[1] - 3, "T2 = 18"))
    w(dimH(TA(0, 0)[0], TA(65, 0)[0], TA(0, 17)[1], TA(0, 0)[1] - 3, TA(65, 0)[1] - 3, "W1 = 65（与背板内面齐平）"))
    w(dimH(TA(-8, 0)[0], TA(0, 0)[0], TA(0, 11)[1], TA(-8, 3.8)[1] - 3, TA(0, 3.8)[1] - 3, "F2 = 8", tdx=-34))
    w(dimH(TA(0, 0)[0], TA(M.FAN_Y0, 0)[0], TA(0, M.Z_FAN_BOT - 7)[1], TA(0, M.Z_FAN_BOT)[1], TA(5, M.Z_FAN_BOT)[1] + 3, "G4 = 5", tdy=14))
    w(dimH(TA(32.5, 0)[0], TA(65, 0)[0], TA(0, M.Z_FAN_BOT - 7)[1], TA(32.5, -34)[1], TA(65, M.Z_FAN_BOT - 4)[1], "O2 = 32.5", tdy=14))
    w(callout(*TA(-3, 0.8), *TA(-21, -12), "EVA → 背板端面", "end"))
    w(callout(*TA(1.9, -21), *TA(22, -44), "TPU 圈 1.5×2（径向压 0.4）"))
    w(callout(*TA(0.8, -70), *TA(22, -84), "背侧直壁 · 外壁 y = 0.8（距背板 0.8）"))
    w(callout(*TA(98.3, -75), *TA(118, -52), f"内侧 S 曲线 · 最大悬垂 {OV:.1f}°"))
    w(callout(*TA(30, 2.6), *TA(80, 10), "可选蜂窝格栅 2.4"))
    w(text(*TA(-9, -120), "BACK PANEL 背板", "sl", rot=-90)); w(text(*TA(108, -9), "BOARD 顶板 18", "sl"))

    # ================= 3. FRONT ELEVATION =================
    se = 1.75; EX, EY = 380, 620
    TE = lambda x, z: (EX + se * x, EY - se * z)
    w(vtitle(30, 560, "3 · FRONT ELEVATION · 正视（从柜内看向背板）", "SCALE 1.75:1 · 两只导流罩是同一件 · 风扇假体虚线"))
    w(rect(-205, -18, 205, 0, TE, "", 'fill:#efe7d6;stroke:#111;stroke-width:.6'))
    w(text(*TE(-200, -10), "BOARD 顶板（剖去开孔段）", "sl", "start"))
    for k in ("fan_L", "fan_R"):
        w(path(silhouette(mesh[k], [0, 2]), TE, "", 'fill:#f2f2f2;stroke:#777;stroke-width:.8;stroke-dasharray:6 3'))
    for k in ("duct_L", "duct_R", "cap_L", "cap_R"):
        w(path(silhouette(mesh[k], [0, 2]), TE, "obj", "fill:#fff"))
    w(line(*TE(0, 12), *TE(0, -150), "cl"))
    for s_ in (-1, 1): w(line(*TE(s_ * M.DUCT_CX, -40), *TE(s_ * M.DUCT_CX, -152), "cl"))
    w(dimH(TE(-184, 0)[0], TE(184, 0)[0], TE(0, 20)[1], TE(-184, 3.8)[1] - 3, TE(184, 3.8)[1] - 3, "L2 = 368"))
    w(dimH(TE(-0.5, 0)[0], TE(0.5, 0)[0], TE(0, -40)[1], TE(-0.5, -31)[1], TE(0.5, -31)[1], "G7 = 1（两罩中线间隙）", tdy=16))
    w(dimH(TE(-29.2, 0)[0], TE(29.2, 0)[0], TE(0, M.Z_FAN_BOT - 8)[1], TE(-29.2, M.Z_FAN_BOT)[1], TE(29.2, M.Z_FAN_BOT)[1], "G6 = 58.4（风扇净距）", tdy=15))
    w(dimV(TE(0, -18)[1], TE(0, M.Z_FAN_BOT)[1], TE(200, 0)[0], TE(150, -18)[0], TE(150, M.Z_FAN_BOT)[0], f"H5 = {cl['lowest_point_below_board_underside']:.0f}"))
    w(callout(*TE(-169.1, -62), *TE(-200, -95), "S 曲线：套筒外 177.4 → 风扇 120", "start"))

    # ================= 4. EXPLODED =================
    sx_ = 0.9; XX, XY = 1150, 745
    off = {"grille_L": 136, "cap_L": 98, "eva_loop": 62, "ring_L": 14, "duct_L": -14, "fan_L": -42}
    TX = lambda y, z: (XX + sx_ * 1.0 * y, XY - sx_ * z)
    w(vtitle(1005, 560, "4 · EXPLODED · 爆炸图（侧视，左半；右半同）", "SCALE 0.9:1 · 自上而下装配顺序"))
    lab = {"grille_L": "⑤ 可选蜂窝格栅（卡入，顶面齐平）", "cap_L": "① 顶盖 L/R 先胶成一整条，从上放入压 EVA", "eva_loop": "EVA 5×3（一圈，跨中线连续）",
           "ring_L": "② TPU 圈装进套筒槽", "duct_L": "③ 导流罩从柜内上套 · 2×M3 锁热熔铜螺母", "fan_L": "④ TL-C12C + 减振垫，螺丝锁风扇板"}
    for k, dz in off.items():
        m = mesh[k].copy(); m.apply_translation([0, 0, dz])
        poly = silhouette(m, [1, 2])
        st = {"fan_L": 'fill:#f2f2f2;stroke:#777;stroke-width:.8;stroke-dasharray:6 3', "eva_loop": EVA, "ring_L": BLK}.get(k, "fill:#fff;stroke:#111;stroke-width:1.2")
        w(path(poly, TX, "", st))
        zt = m.bounds[1][2]; yt = m.bounds[1][1]
        w(line(*TX(yt + 4, (m.bounds[0][2] + zt) / 2), *TX(150, (m.bounds[0][2] + zt) / 2), "lead"))
        w(text(*TX(152, (m.bounds[0][2] + zt) / 2 - 1.2), lab[k], "nt", "start"))
    w(line(*TX(65, 142), *TX(65, -200), "cl"))

    # ================= 5. DETAILS =================
    DY0 = 935
    # 5a dovetail (plan z = 3.0 + section y = yc)
    DYc = M.DT_YC[0]
    sdp = 13.0; PX0, PY0 = 190, DY0 + 205                     # plan: svg = (PX0 + s*x, PY0 + s*(y - DYc))
    TDp = lambda x, y: (PX0 + sdp * x, PY0 + sdp * (y - DYc))
    w(vtitle(30, DY0, "5A · DETAIL · 中线燕尾（左：平面 z = 3.0 · 右：剖 y = 21.85）", "SCALE 13:1 / 20:1 · L 开盲槽（底封闭、顶开口）· R 榫头从上滑入 · 胶合"))
    w(f'<clipPath id="cpl"><rect x="{f1(TDp(-6.5,0)[0])}" y="{f1(TDp(0,DYc-12)[1])}" width="{f1(sdp*13)}" height="{f1(sdp*24)}"/></clipPath>')
    w('<g clip-path="url(#cpl)">' + path(sect(mesh["cap_L"], [0, 0, 1], [0, 0, 3.0], [0, 1]), TDp, "", CUT2) + path(sect(mesh["cap_R"], [0, 0, 1], [0, 0, 3.0], [0, 1]), TDp, "", CUT) + '</g>')
    w(line(*TDp(0, DYc - 12.5), *TDp(0, DYc + 12.5), "cl"))
    xr_, xt_ = M.SEAM / 2, M.SEAM / 2 - M.DT_LEN; hn = M.DT_NECK / 2; hh = hn + M.DT_GROW
    w(dimV(TDp(0, DYc - hn)[1], TDp(0, DYc + hn)[1], TDp(5.0, 0)[0], TDp(xr_, DYc - hn)[0] + 2, TDp(xr_, DYc + hn)[0] + 2, f"颈宽 {M.DT_NECK:g}", tdy=4))
    w(dimV(TDp(0, DYc - hh)[1], TDp(0, DYc + hh)[1], TDp(-5.2, 0)[0], TDp(xt_, DYc - hh)[0] - 2, TDp(xt_, DYc + hh)[0] - 2, f"头宽 {M.DT_NECK + 2 * M.DT_GROW:.1f}", side="l", tdy=4))
    w(dimH(TDp(xt_, 0)[0], TDp(xr_, 0)[0], TDp(0, DYc + 8.6)[1], TDp(xt_, DYc + hh)[1] + 2, TDp(xr_, DYc + hn)[1] + 2, f"榫长 {M.DT_LEN:g}", tdy=14))
    w(callout(*TDp(-1.4, DYc - 5.9), *TDp(-6.0, DYc - 9.6), f"侧面角 {M.DT_FLANK:g}°", "end"))
    w(callout(*TDp(xt_ - 0.1, DYc - 2.0), *TDp(-6.0, DYc - 11.2), f"间隙 {M.DT_CLR}", "end"))
    w(text(PX0 + sdp * 0.1, TDp(0, DYc - 12.5)[1] - 4, f"↓ 接缝 {M.SEAM}（胶线）", "sl"))
    w(text(*TDp(-3.2, DYc + 11.8), "CAP L 槽", "sl")); w(text(*TDp(3.2, DYc + 11.8), "CAP R 榫", "sl"))
    # side section
    ssd = 18.0; SX0, SY0 = 440, DY0 + 150
    TDs = lambda x, z: (SX0 + ssd * x, SY0 - ssd * (z - 2.4))
    w(f'<clipPath id="cps"><rect x="{f1(TDs(-5,0)[0])}" y="{f1(TDs(0,5.0)[1])}" width="{f1(ssd*10)}" height="{f1(ssd*5.4)}"/></clipPath>')
    w('<g clip-path="url(#cps)">' + path(sect(mesh["cap_L"], [0, 1, 0], [0, DYc, 0], [0, 2]), TDs, "", CUT2) + path(sect(mesh["cap_R"], [0, 1, 0], [0, DYc, 0], [0, 2]), TDs, "", CUT) + '</g>')
    w(dimV(TDs(0, M.Z_FL_TOP)[1], TDs(0, M.Z_TAB_BOT)[1], TDs(-4.2, 0)[0], TDs(xt_, M.Z_FL_TOP)[0] - 2, TDs(xt_, M.Z_TAB_BOT)[0] - 2, f"榫厚 {M.Z_FL_TOP - M.Z_TAB_BOT:.1f}", side="l", tdy=4))
    w(dimV(TDs(0, M.Z_FL_BOT)[1], TDs(0, M.Z_SLOT_FLOOR)[1], TDs(4.6, 0)[0], TDs(M.SEAM / 2 + 1.6, M.Z_FL_BOT)[0], TDs(M.SEAM / 2 + 1.6, M.Z_SLOT_FLOOR)[0], f"槽底 {M.DT_FLOOR:g}", tdy=4))
    w(callout(*TDs(-1.6, M.Z_SLOT_FLOOR + 0.1), *TDs(-3.4, 0.2), f"底隙 {M.DT_CLR}", "end"))
    w(text(SX0, SY0 + 90, "榫头顶面与翻边顶面齐平；翻边厚 2.8（z = 1.0 … 3.8）", "sl"))
    w(text(SX0, SY0 + 106, "槽顶开口：R 从上往下滑入（0…4 mm 插入扫描，0 干涉）", "sl"))
    w(text(SX0, SY0 + 122, "槽底封闭 → 胶水不漏进柜内，接缝由胶线密封", "sl"))

    # 5b back flange on the back-panel end face + seam crossing (section x = 178, y-z)
    sb = 8.5; BX, BY = 600, DY0 + 100
    TB = lambda y, z: (BX + sb * (y + 22), BY - sb * z)
    w(vtitle(600, DY0, "5B · DETAIL · 背侧翻边落在背板端面", "SCALE 8.5:1 · 剖 x = 178（短边 EVA 横跨接缝 y = 0）"))
    w(rect(-22, -9, 0, 0, TB, "", HATCH)); w(rect(0, -9, 22, 0, TB, "", 'fill:url(#hp2);stroke:#111;stroke-width:.8;opacity:.55'))
    w(f'<clipPath id="cpb"><rect x="{f1(TB(-22,0)[0])}" y="{f1(TB(0,7)[1])}" width="{f1(sb*44)}" height="{f1(sb*17)}"/></clipPath>')
    w('<g clip-path="url(#cpb)">' + path(sect(mesh["cap_R"], [1, 0, 0], [178, 0, 0], [1, 2]), TB, "", CUT) + path(sect(mesh["eva_loop"], [1, 0, 0], [178, 0, 0], [1, 2]), TB, "", EVA) + "</g>")
    w(line(*TB(0, 0), *TB(0, -9), "thin", "stroke:#c0392b;stroke-width:1.8"))
    w(text(*TB(-11, -5.5), "背板 18（顶端面）", "sl")); w(text(*TB(11, -5.5), "顶板 18", "sl"))
    w(dimH(TB(-8, 0)[0], TB(0, 0)[0], TB(0, 6.2)[1], TB(-8, 3.8)[1] - 2, TB(0, 3.8)[1] - 2, "F2 = 8"))
    w(dimH(TB(-18, 0)[0], TB(-8, 0)[0], TB(0, 6.2)[1], TB(-18, 0)[1] - 2, TB(-8, 3.8)[1] - 2, "余 10"))
    w(callout(*TB(-3, 0.75), *TB(-17, -12), "EVA 5×3 → 1.5（槽深 0.5）"))
    w(callout(*TB(0, -7), *TB(4, -12), "接缝 y = 0 · 被 EVA 盖住"))
    w(text(*TB(0, -15.2), "背侧长边 EVA 在 y = −5.5…−0.5，整条落在背板端面上", "sl"))

    # 5c back side sleeve (section x = -89.2)
    sc = 5.6; CX_, CY_ = 1005, DY0 + 52
    TC = lambda y, z: (CX_ + sc * (y + 22), CY_ - sc * z)
    w(vtitle(1005, DY0, "5C · DETAIL · 背侧套接", "SCALE 5.6:1 · 剖 x = −89.2"))
    w(f'<clipPath id="cpc"><rect x="{f1(TC(-22,0)[0])}" y="{f1(TC(0,6)[1])}" width="{f1(sc*36)}" height="{f1(sc*45)}"/></clipPath>')
    w('<g clip-path="url(#cpc)">' + path([[(-22, -40), (0, -40), (0, 0), (-22, 0)]], TC, "", HATCH)
      + path(sect(mesh["cap_L"], [1, 0, 0], [-M.DUCT_CX, 0, 0], [1, 2]), TC, "", CUT2) + path(sect(mesh["duct_L"], [1, 0, 0], [-M.DUCT_CX, 0, 0], [1, 2]), TC, "", CUT)
      + path(sect(mesh["ring_L"], [1, 0, 0], [-M.DUCT_CX, 0, 0], [1, 2]), TC, "", BLK) + path(sect(mesh["eva_loop"], [1, 0, 0], [-M.DUCT_CX, 0, 0], [1, 2]), TC, "", EVA) + "</g>")
    w(callout(*TC(0.35, -9), *TC(9, -4), "孔边间隙 0.35"))
    w(callout(*TC(3.05, -25), *TC(9, -13), "插入段背面 y = 3.05"))
    w(callout(*TC(1.9, -21), *TC(9, -22), "TPU 1.5×2"))
    w(callout(*TC(0.8, -35), *TC(9, -31), "罩外壁 y = 0.8"))
    w(text(*TC(-11, -20), "背板", "sl", rot=-90))

    # 5d front sleeve + TPU + M3 (section x = -19.2)
    sg = 5.6; GX, GY = 1345, DY0 + 52
    TG = lambda y, z: (GX + sg * (y - 52), GY - sg * z)
    xs = -M.DUCT_CX + M.SCREW_DX
    w(vtitle(1345, DY0, f"5D · DETAIL · 套接 + TPU + M3", f"SCALE 5.6:1 · 剖 x = {xs:.1f} · 柜内侧横向锁紧，不在背板侧"))
    w(f'<clipPath id="cpg"><rect x="{f1(TG(52,0)[0])}" y="{f1(TG(0,6)[1])}" width="{f1(sg*30)}" height="{f1(sg*45)}"/></clipPath>')
    w('<g clip-path="url(#cpg)">' + path([[(65, -18), (85, -18), (85, 0), (65, 0)]], TG, "", HATCH)
      + path(sect(mesh["cap_L"], [1, 0, 0], [xs, 0, 0], [1, 2]), TG, "", CUT2) + path(sect(mesh["duct_L"], [1, 0, 0], [xs, 0, 0], [1, 2]), TG, "", CUT)
      + path(sect(mesh["ring_L"], [1, 0, 0], [xs, 0, 0], [1, 2]), TG, "", BLK) + path(sect(mesh["eva_loop"], [1, 0, 0], [xs, 0, 0], [1, 2]), TG, "", EVA) + "</g>")
    zs = M.Z_SCREW; yb = M.SKO_Y1 + M.SBOSS_OUT
    w(rect(yb - M.SC_CB_DEPTH, zs - 2.75, yb, zs + 2.75, TG, "", 'fill:#bbb;stroke:#111;stroke-width:.7'))
    w(rect(yb - M.SC_CB_DEPTH - 8, zs - 1.5, yb - M.SC_CB_DEPTH, zs + 1.5, TG, "", 'fill:#ddd;stroke:#111;stroke-width:.7'))
    w(rect(M.INS_Y1 - 4, zs - 2.5, M.INS_Y1, zs + 2.5, TG, "", 'fill:#c8a24a;stroke:#111;stroke-width:.7;opacity:.85'))
    w(callout(*TG(yb, zs + 2), *TG(80, -14), "M3×8 · Ø3.4 / 沉孔 Ø6.2×2.5"))
    w(callout(*TG(M.INS_Y1 - 2, zs - 2.5), *TG(80, -34), "热熔铜螺母 M3×4×5（Ø4×5）"))
    w(callout(*TG(65.3, -21), *TG(80, -4), "TPU 圈"))
    w(dimV(TG(0, -18.3)[1], TG(0, -29)[1], TG(56, 0)[0], TG(64.65, -18.3)[0], TG(62.45, -29)[0], "10.7", side="l"))

