"""全例題の検証スクリプト（NN_*/check.py）を順に実行する。

使い方：python3 run_all.py      （1つでも不合格なら終了コード 1）
"""
import glob
import os
import subprocess
import sys

root = os.path.dirname(os.path.abspath(__file__))
checks = sorted(glob.glob(os.path.join(root, "[0-9][0-9]_*", "check.py")))
failed = []
for c in checks:
    name = os.path.basename(os.path.dirname(c))
    print(f"\n######## {name} ########", flush=True)
    r = subprocess.run([sys.executable, c, "--quick"], cwd=os.path.dirname(c))
    if r.returncode != 0:
        failed.append(name)

print(f"\n== {len(checks)} 題中 {len(checks) - len(failed)} 題が合格 ==")
if failed:
    print("不合格：", ", ".join(failed))
sys.exit(1 if failed or not checks else 0)
