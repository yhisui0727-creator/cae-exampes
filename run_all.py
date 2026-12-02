"""全例題の検証スクリプト（NN_*/check.py）を順に実行する。

使い方：python3 run_all.py      （1つでも不合格なら終了コード 1）

別の ccx で確かめるとき（例：Windows で PrePoMax に付いてくる ccx）は、環境変数 CCX にその場所を入れる。
  PowerShell： $env:CCX = "C:\\...\\ccx.exe"; python run_all.py
"""
import glob
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import ccx  # noqa: E402

try:  # Windows のコンソールでも日本語・記号で止まらないように
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass

root = os.path.dirname(os.path.abspath(__file__))
checks = sorted(glob.glob(os.path.join(root, "[0-9][0-9]_*", "check.py")))
env = dict(os.environ, PYTHONUTF8="1")
print(f"ccx：{ccx.CCX}（{ccx.version()}）")
failed = []
for c in checks:
    name = os.path.basename(os.path.dirname(c))
    print(f"\n######## {name} ########", flush=True)
    r = subprocess.run([sys.executable, c, "--quick"], cwd=os.path.dirname(c), env=env)
    if r.returncode != 0:
        failed.append(name)

print(f"\n== {len(checks)} 題中 {len(checks) - len(failed)} 題が合格 ==")
if failed:
    print("不合格：", ", ".join(failed))
sys.exit(1 if failed or not checks else 0)
