"""CalculiX（ccx）を動かして、結果ファイルから値を読む共通部品。"""
import os
import re
import subprocess
import tempfile


# 使う ccx の場所。環境変数 CCX があればそれを使う（例：PrePoMax に付いてくる Windows 版の ccx）。
CCX = os.environ.get("CCX", "ccx")


def version():
    """ccx のバージョンの文字列（例 "Version 2.21"）。"""
    try:
        r = subprocess.run([CCX, "-v"], capture_output=True, text=True, errors="replace")
    except OSError:
        raise SystemExit(f"ccx が見つかりません：{CCX}（環境変数 CCX の場所を確かめてください）")
    m = re.search(r"Version\s+\S+", r.stdout + r.stderr)
    return m.group(0) if m else "不明"


def run(inp_text, job="job"):
    """入力ファイルの文字列を ccx で解き、(.dat の中身, .frd の中身) を返す。"""
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, f"{job}.inp"), "w", newline="\n") as f:
            f.write(inp_text)
        r = subprocess.run([CCX, "-i", job], cwd=d, capture_output=True, text=True, errors="replace")
        if r.returncode != 0 or "Job finished" not in r.stdout:
            raise RuntimeError("ccx failed:\n" + r.stdout[-2000:])
        with open(os.path.join(d, f"{job}.dat")) as f:
            dat = f.read()
        with open(os.path.join(d, f"{job}.frd")) as f:
            frd = f.read()
    return dat, frd


def dat_displacement(dat, node):
    """.dat の "displacements" の表から、節点の (ux, uy, uz) [mm] を読む（*NODE PRINT の出力）。"""
    block = re.search(r"displacements.*?\n\s*\n(.*?)(?:\n\s*\n|\Z)", dat, re.S).group(1)
    for line in block.splitlines():
        v = line.split()
        if v and int(v[0]) == node:
            return tuple(float(x) for x in v[1:4])
    raise KeyError(node)


def frd_value(frd, block, node, comp):
    """.frd の結果ブロック（"DISP"・"STRESS" など）から、節点の成分 comp（0 始まり）を読む。

    STRESS の成分順：0 = SXX、1 = SYY、2 = SZZ、3 = SXY、4 = SYZ、5 = SZX。
    """
    start = frd.index(f"-4  {block}")
    for line in frd[start:].splitlines():
        if line.startswith(" -3"):
            break
        if line.startswith(" -1") and int(line[3:13]) == node:
            return float(line[13 + 12 * comp: 25 + 12 * comp])
    raise KeyError(node)


def report(cases, results):
    """検証ケースの表を表示し、全部合格なら True を返す。

    cases：(名前, 期待値, 単位, 許容誤差[%]) の並び。results：FEM の値の並び。
    """
    ok = True
    for (name, expect, unit, tol), got in zip(cases, results):
        err = (got - expect) / expect * 100
        passed = abs(err) <= tol
        ok &= passed
        print(f"{'OK ' if passed else 'NG '} {name}: 期待 {expect:.4g} {unit} / FEM {got:.4g} {unit}"
              f" / 差 {err:+.2f}% (許容 ±{tol}%)")
    return ok
