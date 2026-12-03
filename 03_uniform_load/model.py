"""例題03 等分布荷重の単純支持梁：CalculiX 入力ファイル(.inp)を作る。

単位系：長さ mm、力 N、応力・圧力・ヤング率 MPa（= N/mm²）。
座標：x = 梁の長さ方向、y = 幅方向、z = 高さ方向（z = 0 が下面）。
荷重：上面全体に一様な圧力 p = w / b [MPa]（w は梁の長さ 1 mm あたりの荷重 [N/mm]）。

half=True（本文のモデル）：左右対称なので、左半分（0 ≤ x ≤ L/2）だけを作る。
- 対称面（x = L/2 の面）：ux = 0（左右対称なら、真ん中の断面は x 方向に動かない）
- 支点（x = 0, z = 0 の下面の線）：uz = 0
- 横ずれ止め：左下の角の1節点だけ uy = 0
half=False（比べる用）：全体を作り、例題02と同じピン＋ローラーで支える。
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from hexmesh import BoxMesh, nset_lines  # noqa: E402


def build_inp(L, b, h, nx, ny, nz, etype, w, E, nu, half=True):
    """nx は「作るモデルの」長さ方向の分割数（half=True なら L/2 を nx 分割）。"""
    Lm = L / 2 if half else L
    m = BoxMesh(Lm, b, h, nx, ny, nz, etype)
    xm = m.NX if half else m.NX // 2  # 梁の真ん中（x = L/2）の格子添字
    mid = m.nid[(xm, m.NY // 2, m.NZ // 2)]  # 中央断面の中心（たわみを読む点）
    mbot = m.nid[(xm, m.NY // 2, 0)]  # 中央の下面の中心（応力を読む点）
    corner = m.nid[(0, 0, 0)]
    left = m.nodes_where(lambda i, j, k: i == 0 and k == 0)
    p = w / b  # 上面の圧力 [MPa]

    lines = ["*HEADING", f"Uniform load {'half' if half else 'full'} {etype} L={L} b={b} h={h} w={w}",
             "*NODE, NSET=NALL"]
    lines += m.node_lines
    lines += [f"*ELEMENT, TYPE={etype}, ELSET=EALL"] + m.elem_lines
    lines += nset_lines("LEFT", left)
    if half:
        lines += nset_lines("SYM", m.nodes_where(lambda i, j, k: i == m.NX))
    else:
        lines += nset_lines("RIGHT", m.nodes_where(lambda i, j, k: i == m.NX and k == 0))
    lines += ["*NSET, NSET=CORNER", f"{corner},",
              "*NSET, NSET=MID", f"{mid},",
              "*NSET, NSET=MBOT", f"{mbot},"]
    # 上面（要素の面 S2 = 節点 5-8-7-6）をまとめて「面 TOP」として定義する。
    # PrePoMax は要素ごとの *DLOAD を読み込めないので、面 + *DSLOAD で圧力をかける。
    lines += ["*SURFACE, NAME=TOP, TYPE=ELEMENT"] + [f"{e}, S2" for e in m.top_elements()]
    lines += ["*MATERIAL, NAME=STEEL", "*ELASTIC", f"{E}, {nu}",
              "*SOLID SECTION, ELSET=EALL, MATERIAL=STEEL",
              "*STEP", "*STATIC", "*BOUNDARY"]
    if half:
        lines += ["LEFT, 3, 3, 0.", "SYM, 1, 1, 0."]
    else:
        lines += ["LEFT, 1, 1, 0.", "LEFT, 3, 3, 0.", "RIGHT, 3, 3, 0."]
    lines += ["CORNER, 2, 2, 0.", "*DSLOAD",
              f"TOP, P, {p:.9g}"]  # 正の圧力 = 面を押す向き（上面なら下向き）
    lines += ["*NODE PRINT, NSET=MID", "U",
              "*NODE FILE", "U",
              "*EL FILE", "S",
              "*END STEP"]
    return "\n".join(lines) + "\n"
