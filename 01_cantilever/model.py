"""例題01 片持ち梁：CalculiX 入力ファイル(.inp)を作る。

単位系：長さ mm、力 N、応力・ヤング率 MPa（= N/mm²）。
座標：x = 梁の長さ方向（x=0 を固定）、y = 幅方向、z = 高さ方向。
荷重：先端面 x=L に下向き（-z）の合計 P [N] を一様なせん断として与える。
"""


def build_inp(L, b, h, nx, ny, nz, etype, P, E, nu):
    quad = etype.startswith("C3D20")
    s = 2 if quad else 1  # 2次要素は半分の間隔で格子を作る
    NX, NY, NZ = nx * s, ny * s, nz * s

    def used(i, j, k):
        # 2次要素では「奇数の添字が2つ以上」の点（面の中心・体の中心）は使わない
        return (not quad) or ((i % 2) + (j % 2) + (k % 2) <= 1)

    nid = {}
    lines = ["*HEADING", f"Cantilever {etype} L={L} b={b} h={h}", "*NODE, NSET=NALL"]
    n = 0
    for k in range(NZ + 1):
        for j in range(NY + 1):
            for i in range(NX + 1):
                if used(i, j, k):
                    n += 1
                    nid[(i, j, k)] = n
                    lines.append(f"{n}, {L*i/NX:.9g}, {b*j/NY:.9g}, {h*k/NZ:.9g}")

    lines.append(f"*ELEMENT, TYPE={etype}, ELSET=EALL")
    e = 0
    end_faces = []  # 先端面(x=L)にある要素の面：(角4点, 辺中点4点)
    for k in range(nz):
        for j in range(ny):
            for i in range(nx):
                I, J, K = i * s, j * s, k * s
                c = [(I, J, K), (I + s, J, K), (I + s, J + s, K), (I, J + s, K),
                     (I, J, K + s), (I + s, J, K + s), (I + s, J + s, K + s), (I, J + s, K + s)]
                conn = [nid[p] for p in c]
                if quad:
                    m = [(I + 1, J, K), (I + 2, J + 1, K), (I + 1, J + 2, K), (I, J + 1, K),
                         (I + 1, J, K + 2), (I + 2, J + 1, K + 2), (I + 1, J + 2, K + 2), (I, J + 1, K + 2),
                         (I, J, K + 1), (I + 2, J, K + 1), (I + 2, J + 2, K + 1), (I, J + 2, K + 1)]
                    conn += [nid[p] for p in m]
                e += 1
                # CalculiX は1行16個まで。20節点要素は2行に分ける
                vals = [str(e)] + [str(v) for v in conn]
                lines.append(", ".join(vals[:16]) + ("," if len(vals) > 16 else ""))
                if len(vals) > 16:
                    lines.append(", ".join(vals[16:]))
                if i == nx - 1:
                    X = NX
                    corners = [(X, J, K), (X, J + s, K), (X, J + s, K + s), (X, J, K + s)]
                    mids = [(X, J + 1, K), (X, J + 2, K + 1), (X, J + 1, K + 2), (X, J, K + 1)] if quad else []
                    end_faces.append((corners, mids))

    # 先端面の等価節点力（一様せん断 τ = P/(b·h) を各要素面に割り振る）
    fe = P / (ny * nz)  # 要素面1つあたりの力
    force = {}
    for corners, mids in end_faces:
        wc, wm = ((-1 / 12, 1 / 3) if quad else (1 / 4, 0))  # 8節点面の整合荷重：角 -1/12、辺中点 1/3
        for p in corners:
            force[nid[p]] = force.get(nid[p], 0) + wc * fe
        for p in mids:
            force[nid[p]] = force.get(nid[p], 0) + wm * fe

    fixed = [nid[p] for p in nid if p[0] == 0]
    tip = nid[(NX, NY // 2, NZ // 2)]  # 先端面の中心（たわみを読む点）
    mid_top = nid[(NX // 2, NY // 2, NZ)]  # 中央 x=L/2・上面の中心（応力を読む点）

    lines += ["*NSET, NSET=FIX"] + [f"{v}," for v in fixed]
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
