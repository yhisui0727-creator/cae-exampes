"""例題02 単純支持梁の中央集中荷重：CalculiX で解いて理論解と比べる。

使い方：python3 check.py      （ccx が必要。終了コード 0 = 検証ケースすべて合格）

単位系：mm, N, MPa。
"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import ccx  # noqa: E402
from model import build_inp  # noqa: E402


# ---- 理論解（材料力学の教科書の公式） ----
def mid_deflection(P, L, E, I):
    """中央のたわみ δ = P·L³ / (48·E·I)   [mm]"""
    return P * L**3 / (48 * E * I)


def bending_stress(P, L, x, c, I):
    """位置 x（0 ≤ x ≤ L/2）の曲げ応力 σ = M·c / I,  M = (P/2)·x   [MPa]"""
    return (P / 2) * x * c / I


# ---- 検証ケース（期待値は電卓計算。ソルバーの出力をコピーしたものではない） ----
# 許容誤差は計算前に決めた：梁の公式が無視するせん断変形は L/h = 20 で約 +0.8 %
# （δs = P·L/(4·κ·G·A) で見積もり）。荷重点の局所的なへこみも加わるので、たわみは ±2 %。
E, NU = 200000.0, 0.3  # 鋼の代表値
CASES = [
    # 名前, L, b, h, P, 量, 期待値, 許容誤差[%]
    # 電卓：I = 20·20³/12 = 13333.3 mm⁴、δ = 1000·400³/(48·200000·13333.3) = 0.500 mm
    ("中央たわみ L=400 h=20 P=1000", 400, 20, 20, 1000, "defl", 0.500, 2.0),
    # 電卓：x = L/4 = 100 mm で M = 500·100 = 50000 N·mm、σ = 50000·10/13333.3 = 37.5 MPa（下面は引張）
    ("L/4 の下面応力 L=400", 400, 20, 20, 1000, "stress", 37.5, 2.0),
    # 電卓：I = 20·10³/12 = 1666.67 mm⁴、δ = 100·200³/(48·200000·1666.67) = 0.0500 mm
    ("中央たわみ L=200 h=10 P=100", 200, 20, 10, 100, "defl", 0.0500, 2.0),
    # 電卓：δ = 500·600³/(48·200000·13333.3) = 0.84375 mm
    ("中央たわみ L=600 h=20 P=500", 600, 20, 20, 500, "defl", 0.84375, 2.0),
]


def solve(L, b, h, P, etype="C3D20R", nx=None, ny=4, nz=4, overconstrained=False):
    """(中央たわみ [mm, 下向き正], L/4 下面の σxx [MPa]) を返す。"""
    nx = nx or int(round(L / 5))  # 長さ方向は 5 mm ごと
    inp = build_inp(L, b, h, nx, ny, nz, etype, P, E, NU, overconstrained)
    dat, frd = ccx.run(inp)
    mid = int(re.search(r"\*NSET, NSET=MID\n(\d+)", inp).group(1))
    qbot = int(re.search(r"\*NSET, NSET=QBOT\n(\d+)", inp).group(1))
    return -ccx.dat_displacement(dat, mid)[2], ccx.frd_value(frd, "STRESS", qbot, 0)


def main():
    print("== 例題02 単純支持梁：検証ケース（C3D20R：2次の六面体要素） ==")
    results = []
    for _, L, b, h, P, q, _, _ in CASES:
        defl, sxx = solve(L, b, h, P)
        results.append(defl if q == "defl" else sxx)
    ok = ccx.report([(c[0], c[6], "mm" if c[5] == "defl" else "MPa", c[7]) for c in CASES], results)

    # 理論式そのものも電卓値と一致するか（式の写し間違いの確認）
    I = 20 * 20**3 / 12
    assert abs(mid_deflection(1000, 400, E, I) - 0.500) < 1e-6
    assert abs(bending_stress(1000, 400, 100, 10, I) - 37.5) < 1e-6

    if "--quick" not in sys.argv:
        print("\n== 参考：メッシュを細かくしたとき（L=400, 期待 0.500 mm / 37.5 MPa） ==")
        for nx, n in [(40, 2), (80, 4), (160, 8)]:
            d, s = solve(400, 20, 20, 1000, nx=nx, ny=n, nz=n)
            print(f"{nx:3d}×{n}×{n}: たわみ {d:.4f} mm ({(d/0.5-1)*100:+.2f}%)  応力 {s:.2f} MPa ({(s/37.5-1)*100:+.2f}%)")
        print("\n== 参考：拘束しすぎの失敗例（右の支点も ux = 0 にする） ==")
        d, s = solve(400, 20, 20, 1000, overconstrained=True)
        print(f"両端ピン : たわみ {d:.4f} mm ({(d/0.5-1)*100:+.1f}%)  応力 {s:.2f} MPa ({(s/37.5-1)*100:+.1f}%)")
        print("\n== 参考：ν = 0（ポアソン効果なし）のとき ==")
        global NU
        NU, keep = 0.0, NU
        d, s = solve(400, 20, 20, 1000)
        NU = keep
        print(f"ν = 0    : たわみ {d:.4f} mm ({(d/0.5-1)*100:+.2f}%)")

    print("\n結果:", "すべて合格" if ok else "不合格あり")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
