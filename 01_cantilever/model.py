"""例題01 片持ち梁：CalculiX 入力ファイル(.inp)を作る。

単位系：長さ mm、力 N、応力・ヤング率 MPa（= N/mm²）。
座標：x = 梁の長さ方向（x=0 を固定）、y = 幅方向、z = 高さ方向。
荷重：先端面 x=L に下向き（-z）の合計 P [N] を一様なせん断として与える。
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from hexmesh import BoxMesh, nset_lines  # noqa: E402


def build_inp(L, b, h, nx, ny, nz, etype, P, E, nu):
    m = BoxMesh(L, b, h, nx, ny, nz, etype)
    force = m.face_x_shear(m.NX, P)  # 先端面の等価節点力
    fixed = m.nodes_where(lambda i, j, k: i == 0)  # x = 0 の面を全部固定
    tip = m.nid[(m.NX, m.NY // 2, m.NZ // 2)]  # 先端面の中心（たわみを読む点）
    mid_top = m.nid[(m.NX // 2, m.NY // 2, m.NZ)]  # 中央 x=L/2・上面の中心（応力を読む点）

    lines = ["*HEADING", f"Cantilever {etype} L={L} b={b} h={h}", "*NODE, NSET=NALL"]
    lines += m.node_lines
    lines += [f"*ELEMENT, TYPE={etype}, ELSET=EALL"] + m.elem_lines
    lines += nset_lines("FIX", fixed)
    lines += ["*NSET, NSET=TIP", f"{tip},", "*NSET, NSET=MIDTOP", f"{mid_top},"]
    lines += ["*MATERIAL, NAME=STEEL", "*ELASTIC", f"{E}, {nu}",
              "*SOLID SECTION, ELSET=EALL, MATERIAL=STEEL",
              "*STEP", "*STATIC",
              "*BOUNDARY", "FIX, 1, 3, 0.",
              "*CLOAD"]
    lines += [f"{node}, 3, {-f:.9g}" for node, f in sorted(force.items())]
    lines += ["*NODE PRINT, NSET=TIP", "U",
              "*NODE FILE, NSET=MIDTOP", "U",
              "*EL FILE", "S",
              "*END STEP"]
    return "\n".join(lines) + "\n"
