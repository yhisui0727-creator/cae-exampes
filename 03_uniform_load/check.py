"""例題03 等分布荷重の単純支持梁：CalculiX で解いて理論解と比べる。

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
def mid_deflection(w, L, E, I):
    """中央のたわみ δ = 5·w·L⁴ / (384·E·I)   [mm]"""
    return 5 * w * L**4 / (384 * E * I)


def mid_stress(w, L, c, I):
    """中央の曲げ応力 σ = M·c / I,  M = w·L² / 8   [MPa]"""
    return w * L**2 / 8 * c / I


# ---- 検証ケース（期待値は電卓計算。ソルバーの出力をコピーしたものではない） ----
# 許容誤差は計算前に決めた：等分布荷重の単純支持梁では、せん断変形の割合は
# δs/δ = 0.8·E·h²/(κ·G·L²) で、h/L = 1/20 なら約 +0.6 %。支点の局所変形も加わるので、たわみは ±2 %。
E, NU = 200000.0, 0.3  # 鋼の代表値
CASES = [
    # 名前, L, b, h, w[N/mm], 量, 期待値, 許容誤差[%]
    # 電卓：I = 20·20³/12 = 13333.3 mm⁴、δ = 5·5·400⁴/(384·200000·13333.3) = 0.625 mm
    ("中央たわみ L=400 h=20 w=5", 400, 20, 20, 5, "defl", 0.625, 2.0),
    # 電卓：M = 5·400²/8 = 100000 N·mm、σ = 100000·10/13333.3 = 75.0 MPa（下面は引張）
    ("中央の下面応力 L=400", 400, 20, 20, 5, "stress", 75.0, 2.0),
    # 電卓：I = 20·10³/12 = 1666.67 mm⁴、δ = 5·1·200⁴/(384·200000·1666.67) = 0.0625 mm
    ("中央たわみ L=200 h=10 w=1", 200, 20, 10, 1, "defl", 0.0625, 2.0),
    # 電卓：δ = 5·2·600⁴/(384·200000·13333.3) = 1.265625 mm
    ("中央たわみ L=600 h=20 w=2", 600, 20, 20, 2, "defl", 1.265625, 2.0),
]


def solve(L, b, h, w, etype="C3D20R", nx=None, ny=4, nz=4, half=True):
    """(中央たわみ [mm, 下向き正], 中央下面の σxx [MPa]) を返す。"""
    Lm = L / 2 if half else L
    nx = nx or int(round(Lm / 5))  # 長さ方向は 5 mm ごと
    inp = build_inp(L, b, h, nx, ny, nz, etype, w, E, NU, half)
    dat, frd = ccx.run(inp)
    mid = int(re.search(r"\*NSET, NSET=MID\n(\d+)", inp).group(1))
    mbot = int(re.search(r"\*NSET, NSET=MBOT\n(\d+)", inp).group(1))
    return -ccx.dat_displacement(dat, mid)[2], ccx.frd_value(frd, "STRESS", mbot, 0)


def main():
    print("== 例題03 等分布荷重の単純支持梁：検証ケース（半分モデル、C3D20R） ==")
    results = []
    for _, L, b, h, w, q, _, _ in CASES:
        defl, sxx = solve(L, b, h, w)
        results.append(defl if q == "defl" else sxx)
    ok = ccx.report([(c[0], c[6], "mm" if c[5] == "defl" else "MPa", c[7]) for c in CASES], results)

    # 理論式そのものも電卓値と一致するか（式の写し間違いの確認）
    I = 20 * 20**3 / 12
    assert abs(mid_deflection(5, 400, E, I) - 0.625) < 1e-6
    assert abs(mid_stress(5, 400, 10, I) - 75.0) < 1e-6

    if "--quick" not in sys.argv:
        print("\n== 参考：半分モデルと全体モデルの比較（L=400, 期待 0.625 mm / 75.0 MPa） ==")
        for half in (True, False):
            d, s = solve(400, 20, 20, 5, half=half)
            print(f"{'半分' if half else '全体'}モデル: たわみ {d:.5f} mm ({(d/0.625-1)*100:+.2f}%)  "
                  f"応力 {s:.3f} MPa ({(s/75-1)*100:+.2f}%)")
        print("\n== 参考：メッシュを細かくしたとき（半分モデル L=400） ==")
        for nx, n in [(20, 2), (40, 4), (80, 8)]:
            d, s = solve(400, 20, 20, 5, nx=nx, ny=n, nz=n)
            print(f"{nx:3d}×{n}×{n}: たわみ {d:.5f} mm ({(d/0.625-1)*100:+.2f}%)  応力 {s:.3f} MPa ({(s/75-1)*100:+.2f}%)")
        print("\n== 参考：ν = 0 のとき ==")
        global NU
        NU, keep = 0.0, NU
        d, _ = solve(400, 20, 20, 5)
        NU = keep
        print(f"ν = 0: たわみ {d:.5f} mm ({(d/0.625-1)*100:+.2f}%)")

    print("\n結果:", "すべて合格" if ok else "不合格あり")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
