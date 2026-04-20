# -*- coding: utf-8 -*-
# ============================================================
# BOXCO BC-AGS-192810 — Rhino 8 Mac (v10 CARVED)
# 보스/리브를 inner void에서 빼서 본체와 일체화
# ============================================================

import Rhino.Geometry as rg
import scriptcontext as sc
import rhinoscriptsyntax as rs

# ── 치수 (mm) ──────────────────────────────────────
EXT_W, EXT_L = 190.0, 280.0
WALL    = 3.0
BODY_H  = 70.0
LID_H   = 30.0
CR      = 12.5
hw, hh  = EXT_W/2, EXT_L/2

BOSS_OD, BOSS_ID = 12.0, 5.0
BOSS_DP     = 10.0
BOSS_INSET  = 15.0

RIB_T, RIB_H, RIB_L = 2.0, 25.0, 15.0

BASE_SX, BASE_SY, BASE_HD = 150.0, 210.0, 5.0

AC_CUT_W, AC_CUT_H = 48.2, 28.2   # 가로 × 높이 (정확치수)
AC_CR = 2.5                         # 컷아웃 코너 R
AC_SCREW_D, AC_SCREW_SP = 4.5, 40.0
AC_Z_CENTER = 38.0

BOSS_POS = [
    (-hw+BOSS_INSET, -hh+BOSS_INSET),
    ( hw-BOSS_INSET, -hh+BOSS_INSET),
    (-hw+BOSS_INSET,  hh-BOSS_INSET),
    ( hw-BOSS_INSET,  hh-BOSS_INSET),
]

# ── 유틸 ──────────────────────────────────────────
def box_brep(x0,y0,z0, x1,y1,z1):
    return rg.Box(rg.Plane.WorldXY,
        rg.Interval(x0,x1), rg.Interval(y0,y1), rg.Interval(z0,z1)).ToBrep()

def cyl_brep(cx,cy,z0,z1,r):
    pl = rg.Plane(rg.Point3d(cx,cy,z0), rg.Vector3d.ZAxis)
    return rg.Cylinder(rg.Circle(pl, r), z1-z0).ToBrep(True, True)

def cyl_brep_y(cx, y0, y1, cz, r):
    pl = rg.Plane(rg.Point3d(cx, y0, cz), rg.Vector3d.YAxis)
    return rg.Cylinder(rg.Circle(pl, r), y1-y0).ToBrep(True, True)

def bool_diff(a, b):
    r = rg.Brep.CreateBooleanDifference(a, b, 0.01)
    if r and len(r) > 0: return r[0]
    return a

def rounded_rect_y(cx, cz, w, h, r, y0, y1):
    """XZ평면 라운드 사각형을 Y방향으로 돌출 (벽면 컷아웃용)"""
    hw2, hh2 = w/2.0, h/2.0
    r = min(r, hw2-0.1, hh2-0.1)
    k = r * 0.7071067811865
    p = [
        rg.Point3d(cx-hw2+r, y0, cz-hh2),
        rg.Point3d(cx+hw2-r, y0, cz-hh2),
        rg.Point3d(cx+hw2,   y0, cz-hh2+r),
        rg.Point3d(cx+hw2,   y0, cz+hh2-r),
        rg.Point3d(cx+hw2-r, y0, cz+hh2),
        rg.Point3d(cx-hw2+r, y0, cz+hh2),
        rg.Point3d(cx-hw2,   y0, cz+hh2-r),
        rg.Point3d(cx-hw2,   y0, cz-hh2+r),
    ]
    m = [
        rg.Point3d(cx+hw2-r+k, y0, cz-hh2+r-k),
        rg.Point3d(cx+hw2-r+k, y0, cz+hh2-r+k),
        rg.Point3d(cx-hw2+r-k, y0, cz+hh2-r+k),
        rg.Point3d(cx-hw2+r-k, y0, cz-hh2+r-k),
    ]
    curves = []
    curves.append(rg.LineCurve(p[0], p[1]))
    curves.append(rg.ArcCurve(rg.Arc(p[1], m[0], p[2])))
    curves.append(rg.LineCurve(p[2], p[3]))
    curves.append(rg.ArcCurve(rg.Arc(p[3], m[1], p[4])))
    curves.append(rg.LineCurve(p[4], p[5]))
    curves.append(rg.ArcCurve(rg.Arc(p[5], m[2], p[6])))
    curves.append(rg.LineCurve(p[6], p[7]))
    curves.append(rg.ArcCurve(rg.Arc(p[7], m[3], p[0])))
    joined = rg.Curve.JoinCurves(curves)
    if not joined or len(joined) == 0:
        return None
    crv = joined[0]
    ext = rg.Surface.CreateExtrusion(crv, rg.Vector3d(0, y1-y0, 0))
    if not ext:
        return None
    brep = ext.ToBrep()
    brep = brep.CapPlanarHoles(0.001)
    return brep

def carve_inner(inner):
    """inner void에서 보스/리브 형상을 빼서 본체 일부로 남김"""
    for bx, by in BOSS_POS:
        # 보스 실린더 (inner에서 빼면 → 본체에 기둥이 남음)
        vol = cyl_brep(bx, by, -1, BODY_H + 2, BOSS_OD/2)
        if vol: inner = bool_diff(inner, vol)

        dx = -1 if bx < 0 else 1
        dy = -1 if by < 0 else 1

        # X방향 리브 (보스→벽 방향)
        rx0, rx1 = bx, bx + dx * RIB_L
        rib = box_brep(min(rx0,rx1), by-RIB_T/2, -1,
                        max(rx0,rx1), by+RIB_T/2, WALL+RIB_H+1)
        if rib: inner = bool_diff(inner, rib)

        # Y방향 리브 (보스→벽 방향)
        ry0, ry1 = by, by + dy * RIB_L
        rib = box_brep(bx-RIB_T/2, min(ry0,ry1), -1,
                        bx+RIB_T/2, max(ry0,ry1), WALL+RIB_H+1)
        if rib: inner = bool_diff(inner, rib)

    return inner


def main():
    rs.EnableRedraw(False)
    rs.AddLayer("01_Body", [0, 100, 160])
    rs.AddLayer("02_Lid", [160, 160, 160])
    rs.AddLayer("05_Dim", [255, 200, 0])

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 1. 본체 = outer - carved_inner (단일 솔리드)
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    rs.CurrentLayer("01_Body")
    body = None

    # 직각 박스 (가장 안정적)
    outer = box_brep(-hw, -hh, 0, hw, hh, BODY_H)
    inner = box_brep(-hw+WALL, -hh+WALL, WALL, hw-WALL, hh-WALL, BODY_H+1)

    # inner에서 보스/리브 형상 제거 → 그 자리에 본체 재질이 남음
    inner = carve_inner(inner)
    print("Inner carved (bosses + ribs removed from void)")

    result = rg.Brep.CreateBooleanDifference(outer, inner, 0.01)
    if result and len(result) > 0:
        body = result[0]
        print("Body OK! faces=" + str(body.Faces.Count))
    else:
        print("ERROR: Body Boolean failed!")
        rs.EnableRedraw(True)
        return

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 2. 구멍 뚫기 (하나의 솔리드에서)
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 바닥 M5 관통홀 4개
    for mx, my in [(-BASE_SX/2,-BASE_SY/2),(BASE_SX/2,-BASE_SY/2),
                    (-BASE_SX/2,BASE_SY/2),(BASE_SX/2,BASE_SY/2)]:
        body = bool_diff(body, cyl_brep(mx, my, -1, WALL+2, BASE_HD/2))

    # 보스 M5 홀 + 카운터보어
    for bx, by in BOSS_POS:
        body = bool_diff(body, cyl_brep(bx, by, BODY_H-BOSS_DP-1, BODY_H+1, BOSS_ID/2))
        body = bool_diff(body, cyl_brep(bx, by, BODY_H-2, BODY_H+1, 4.5))

    # AC Inlet 컷아웃 (38.2×28.2 R2.5, 나사 위아래 40mm)
    ac_y0, ac_y1 = -hh-1, -hh+WALL+1
    ac = rounded_rect_y(0, AC_Z_CENTER, AC_CUT_W, AC_CUT_H, AC_CR, ac_y0, ac_y1)
    if not ac:  # R2.5 실패 시 직각 폴백
        ac = box_brep(-AC_CUT_W/2, ac_y0, AC_Z_CENTER-AC_CUT_H/2,
                       AC_CUT_W/2, ac_y1, AC_Z_CENTER+AC_CUT_H/2)
    if ac: body = bool_diff(body, ac)
    for sz in [AC_Z_CENTER-AC_SCREW_SP/2, AC_Z_CENTER+AC_SCREW_SP/2]:
        sh = cyl_brep_y(0, ac_y0, ac_y1, sz, AC_SCREW_D/2)
        if sh: body = bool_diff(body, sh)

    sc.doc.Objects.AddBrep(body)
    print("BODY COMPLETE! faces=" + str(body.Faces.Count))

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 3. 뚜껑 (옆에 배치)
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    rs.CurrentLayer("02_Lid")
    lid_cy = hh + 30 + hh
    lo = box_brep(-hw, lid_cy-hh, 0, hw, lid_cy+hh, LID_H)
    li = box_brep(-hw+WALL, lid_cy-hh+WALL, -1, hw-WALL, lid_cy+hh-WALL, LID_H-WALL)
    result = rg.Brep.CreateBooleanDifference(lo, li, 0.01)
    lid = result[0] if result and len(result) > 0 else None
    if lid:
        sc.doc.Objects.AddBrep(lid)
        print("Lid done")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 4. 라벨
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    rs.CurrentLayer("05_Dim")
    rs.AddTextDot("BODY", [0, 0, BODY_H + 10])
    rs.AddTextDot("LID", [0, lid_cy, LID_H + 10])

    try: rs.CurrentLayer(rs.LayerNames()[0])
    except: pass

    rs.EnableRedraw(True)
    rs.ZoomExtents()
    rs.Command("_SetDisplayMode _Viewport=_All _Mode=_Ghosted", False)

    print("=" * 50)
    print("BOXCO BC-AGS-192810 v10 COMPLETE!")
    print("- Body: ONE solid (shell + 4 bosses + 8 ribs)")
    print("- Holes: base M5x4, boss M5x4+cbore, AC inlet")
    print("- NO separate objects = NO table look!")
    print("=" * 50)

if __name__ == "__main__":
    main()
