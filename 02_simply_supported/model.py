"""例題02 単純支持梁の中央集中荷重：CalculiX 入力ファイル(.inp)を作る。

単位系：長さ mm、力 N、応力・ヤング率 MPa（= N/mm²）。
座標：x = 梁の長さ方向、y = 幅方向、z = 高さ方向（z = 0 が下面）。

支点（下面の幅方向の線で支える）
- 左（x = 0, z = 0）：ピン支点 → ux = uz = 0
- 右（x = L, z = 0）：ローラー支点 → uz = 0（ux は自由）
- 横ずれ止め：左下の角の1節点だけ uy = 0
荷重：上面の中央の線（x = L/2, z = h）に、下向き（−z）の合計 P [N]。

overconstrained=True にすると、右の支点でも ux = 0 にする（拘束しすぎの失敗例）。
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from hexmesh import BoxMesh, nset_lines  # noqa: E402


def build_inp(L, b, h, nx, ny, nz, etype, P, E, nu, overconstrained=False):
    m = BoxMesh(L, b, h, nx, ny, nz, etype)
    left = m.nodes_where(lambda i, j, k: i == 0 and k == 0)
    right = m.nodes_where(lambda i, j, k: i == m.NX and k == 0)
    corner = m.nid[(0, 0, 0)]
    force = m.line_y(m.NX // 2, m.NZ, P)  # 上面中央の線荷重の等価節点力
    mid = m.nid[(m.NX // 2, m.NY // 2, m.NZ // 2)]  # 中央断面の中心（たわみを読む点）
    qbot = m.nid[(m.NX // 4, m.NY // 2, 0)]  # x = L/4 の下面の中心（応力を読む点）

    lines = ["*HEADING", f"Simply supported {etype} L={L} b={b} h={h}", "*NODE, NSET=NALL"]
    lines += m.node_lines
    lines += [f"*ELEMENT, TYPE={etype}, ELSET=EALL"] + m.elem_lines
    lines += nset_lines("LEFT", left) + nset_lines("RIGHT", right)
    lines += ["*NSET, NSET=CORNER", f"{corner},",
              "*NSET, NSET=MID", f"{mid},",
              "*NSET, NSET=QBOT", f"{qbot},"]
    lines += ["*MATERIAL, NAME=STEEL", "*ELASTIC", f"{E}, {nu}",
              "*SOLID SECTION, ELSET=EALL, MATERIAL=STEEL",
              "*STEP", "*STATIC",
              "*BOUNDARY",
              "LEFT, 1, 1, 0.", "LEFT, 3, 3, 0.",
              "RIGHT, 3, 3, 0."]
    if overconstrained:
        lines.append("RIGHT, 1, 1, 0.")
    lines += ["CORNER, 2, 2, 0.", "*CLOAD"]
    lines += [f"{node}, 3, {-f:.9g}" for node, f in sorted(force.items())]
    lines += ["*NODE PRINT, NSET=MID", "U",
              "*NODE FILE", "U",
              "*EL FILE", "S",
              "*END STEP"]
    return "\n".join(lines) + "\n"
