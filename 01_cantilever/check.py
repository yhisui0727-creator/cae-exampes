"""例題01 片持ち梁：CalculiX で解いて理論解と比べる。

使い方：python3 check.py      （ccx が必要。終了コード 0 = 検証ケースすべて合格）

単位系：mm, N, MPa。
"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import ccx  # noqa: E402
from model import build_inp  # noqa: E402


# ---- 理論解（材料力学の教科書の公式。どの材料力学の教科書にも載っている） ----
def tip_deflection(P, L, E, I):
    """先端たわみ δ = P·L³ / (3·E·I)   [mm]"""
    return P * L**3 / (3 * E * I)


def bending_stress(P, L, x, c, I):
    """位置 x の曲げ応力 σ = M·c / I,  M = P·(L − x)   [MPa]"""
    return P * (L - x) * c / I


# ---- 検証ケース（期待値は電卓計算。ソルバーの出力をコピーしたものではない） ----
E, NU = 200000.0, 0.3  # 鋼の代表値 E = 200 GPa、ν = 0.3
CASES = [
    # 名前, L, b, h, P, 量, 期待値, 許容誤差[%]
    # 電卓：I = 20·10³/12 = 1666.67 mm⁴、δ = 100·200³/(3·200000·1666.67) = 0.800 mm
    ("先端たわみ L=200", 200, 20, 10, 100, "defl", 0.800, 1.0),
    # 電卓：σ = 100·(200−100)·5/1666.67 = 30.0 MPa（上面は引張）
    ("中央の上面応力 L=200", 200, 20, 10, 100, "stress", 30.0, 2.0),
    # 電卓：δ = 100·100³/(3·200000·1666.67) = 0.100 mm（長さ半分 → たわみ 1/8）
    ("先端たわみ L=100", 100, 20, 10, 100, "defl", 0.100, 1.0),
    # 電卓：I = 20·20³/12 = 13333.3 mm⁴、δ = 200·300³/(3·200000·13333.3) = 0.675 mm
    ("先端たわみ L=300 h=20 P=200", 300, 20, 20, 200, "defl", 0.675, 1.0),
]


def solve(L, b, h, P, etype, nx=None, ny=4, nz=4):
    """(先端たわみ [mm, 下向き正], 中央上面の σxx [MPa]) を返す。"""
    nx = nx or int(round(L / 5))  # 長さ方向は 5 mm ごと
    inp = build_inp(L, b, h, nx, ny, nz, etype, P, E, NU)
    dat, frd = ccx.run(inp)
    tip = int(re.search(r"\*NSET, NSET=TIP\n(\d+)", inp).group(1))
    mid = int(re.search(r"\*NSET, NSET=MIDTOP\n(\d+)", inp).group(1))
    uz = ccx.dat_displacement(dat, tip)[2]
    sxx = ccx.frd_value(frd, "STRESS", mid, 0)
    return -uz, sxx


def main():
    print("== 例題01 片持ち梁：検証ケース（C3D20R：2次の六面体要素） ==")
    results = []
    for _, L, b, h, P, q, _, _ in CASES:
        defl, sxx = solve(L, b, h, P, "C3D20R")
        results.append(defl if q == "defl" else sxx)
    ok = ccx.report([(c[0], c[6], "mm" if c[5] == "defl" else "MPa", c[7]) for c in CASES], results)

    # 理論式そのものも電卓値と一致するか（式の写し間違いの確認）
    I = 20 * 10**3 / 12
    assert abs(tip_deflection(100, 200, E, I) - 0.800) < 1e-3
    assert abs(bending_stress(100, 200, 100, 5, I) - 30.0) < 1e-6

    if "--quick" not in sys.argv:
        print("\n== 参考：要素の種類でどれだけ変わるか（L=200, 期待 0.800 mm / 30.0 MPa） ==")
        for et in ["C3D8", "C3D8I", "C3D20R"]:
            defl, sxx = solve(200, 20, 10, 100, et)
            print(f"{et:7s}: たわみ {defl:.4f} mm ({(defl/0.8-1)*100:+.1f}%)  応力 {sxx:.2f} MPa ({(sxx/30-1)*100:+.1f}%)")

    print("\n結果:", "すべて合格" if ok else "不合格あり")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
