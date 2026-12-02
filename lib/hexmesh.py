"""直方体（梁・棒）の六面体メッシュを作る共通部品。

単位系：長さ mm。座標は x = 長さ方向、y = 幅方向、z = 高さ方向。
要素：C3D8 / C3D8I（1次、8節点）、C3D20 / C3D20R（2次、20節点）。
"""


class BoxMesh:
    """L × b × h の直方体を nx × ny × nz 個の要素に分けたメッシュ。

    節点は格子の添字 (i, j, k) で指定する。2次要素では格子が半分の間隔になるので、
    座標 (x, y, z) の節点は self.node_at(x, y, z) で探すのが安全。
    """

    def __init__(self, L, b, h, nx, ny, nz, etype):
        self.L, self.b, self.h = L, b, h
        self.nx, self.ny, self.nz = nx, ny, nz
        self.etype = etype
        self.quad = etype.startswith("C3D20")
        s = self.s = 2 if self.quad else 1  # 2次要素は半分の間隔で格子を作る
        self.NX, self.NY, self.NZ = nx * s, ny * s, nz * s

        self.nid = {}  # (i, j, k) → 節点番号
        self.node_lines = []
        n = 0
        for k in range(self.NZ + 1):
            for j in range(self.NY + 1):
                for i in range(self.NX + 1):
                    if self._used(i, j, k):
                        n += 1
                        self.nid[(i, j, k)] = n
                        self.node_lines.append(
                            f"{n}, {L*i/self.NX:.9g}, {b*j/self.NY:.9g}, {h*k/self.NZ:.9g}")

        self.elem_lines = []
        e = 0
        for k in range(nz):
            for j in range(ny):
                for i in range(nx):
                    I, J, K = i * s, j * s, k * s
                    c = [(I, J, K), (I + s, J, K), (I + s, J + s, K), (I, J + s, K),
                         (I, J, K + s), (I + s, J, K + s), (I + s, J + s, K + s), (I, J + s, K + s)]
                    conn = [self.nid[p] for p in c]
                    if self.quad:
                        m = [(I + 1, J, K), (I + 2, J + 1, K), (I + 1, J + 2, K), (I, J + 1, K),
                             (I + 1, J, K + 2), (I + 2, J + 1, K + 2), (I + 1, J + 2, K + 2), (I, J + 1, K + 2),
                             (I, J, K + 1), (I + 2, J, K + 1), (I + 2, J + 2, K + 1), (I, J + 2, K + 1)]
                        conn += [self.nid[p] for p in m]
                    e += 1
                    # CalculiX は1行16個まで。20節点要素は2行に分ける
                    vals = [str(e)] + [str(v) for v in conn]
                    self.elem_lines.append(", ".join(vals[:16]) + ("," if len(vals) > 16 else ""))
                    if len(vals) > 16:
                        self.elem_lines.append(", ".join(vals[16:]))

    def _used(self, i, j, k):
        # 2次要素では「奇数の添字が2つ以上」の点（面の中心・体の中心）は使わない
        return (not self.quad) or ((i % 2) + (j % 2) + (k % 2) <= 1)

    # ---- 節点を探す ----
    def node_at(self, x, y, z):
        """座標 (x, y, z) [mm] にある節点番号。格子点でなければ KeyError。"""
        i = round(x / self.L * self.NX)
        j = round(y / self.b * self.NY)
        k = round(z / self.h * self.NZ)
        return self.nid[(i, j, k)]

    def nodes_where(self, cond):
        """cond(i, j, k) が True になる格子添字の節点番号の一覧（番号順）。"""
        return sorted(n for p, n in self.nid.items() if cond(*p))

    # ---- 要素を探す ----
    def elem_id(self, i, j, k):
        """要素の添字 (i, j, k)（0 ≤ i < nx など）の要素番号。"""
        return k * self.ny * self.nx + j * self.nx + i + 1

    def top_elements(self):
        """上面（z = h）に接する要素の番号の一覧。上面は CalculiX の面番号 2（節点 5-8-7-6）。"""
        return [self.elem_id(i, j, self.nz - 1) for j in range(self.ny) for i in range(self.nx)]

    # ---- 等価節点力 ----
    def face_x_shear(self, X, P):
        """面 x = X（格子添字）全体に、z 方向の合計 P [N] を一様に分けた節点力 {節点: 力}。

        8節点の面（2次要素）の整合荷重：角 −1/12、辺の中点 1/3。
        4節点の面（1次要素）：角 1/4。
        """
        s, force = self.s, {}
        fe = P / (self.ny * self.nz)  # 要素面1つあたりの力
        wc, wm = ((-1 / 12, 1 / 3) if self.quad else (1 / 4, 0))
        for k in range(self.nz):
            for j in range(self.ny):
                J, K = j * s, k * s
                corners = [(X, J, K), (X, J + s, K), (X, J + s, K + s), (X, J, K + s)]
                mids = ([(X, J + 1, K), (X, J + 2, K + 1), (X, J + 1, K + 2), (X, J, K + 1)]
                        if self.quad else [])
                for p in corners:
                    force[self.nid[p]] = force.get(self.nid[p], 0) + wc * fe
                for p in mids:
                    force[self.nid[p]] = force.get(self.nid[p], 0) + wm * fe
        return force

    def line_y(self, I, K, P):
        """x = I、z = K（格子添字）の幅方向の線に、合計 P [N] を一様に分けた節点力 {節点: 力}。

        3節点の辺（2次要素）の整合荷重：両端 1/6、中点 2/3。2節点の辺（1次要素）：両端 1/2。
        """
        s, force = self.s, {}
        fe = P / self.ny  # 辺1本あたりの力
        for j in range(self.ny):
            J = j * s
            ends = [(I, J, K), (I, J + s, K)]
            w_end = 1 / 6 if self.quad else 1 / 2
            for p in ends:
                force[self.nid[p]] = force.get(self.nid[p], 0) + w_end * fe
            if self.quad:
                p = (I, J + 1, K)
                force[self.nid[p]] = force.get(self.nid[p], 0) + 2 / 3 * fe
        return force


def nset_lines(name, nodes):
    """*NSET の行（1行1節点）。"""
    return [f"*NSET, NSET={name}"] + [f"{v}," for v in nodes]
