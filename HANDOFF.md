# 引継ぎ書：PrePoMax での確認（ローカルセッション向け）

ルールは `CLAUDE.md` に従う（研究・インターンに触れない、PrePoMax 以外のアプリは操作しない、push・PR はその都度オーナーに確認）。

## 確認待ちリスト

| 例題 | 読み込むファイル | 読む値（場所） | 期待（CalculiX 2.21） |
|---|---|---|---|
| 03 等分布荷重 | `03_uniform_load/uniform_load_half_L400_C3D20R.inp` | U3（中央断面の中心 x=200, y=10, z=10・節点 1873。History Outputs の MID） | 約 −0.630 mm |
| 〃 | 〃 | S11（中央の下面の中心 x=200, y=10, z=0・節点 325。下面なので Back View。半分モデルの右端＝対称面の下の辺） | 約 75.06 MPa |

> **例題03はまだ止まっている（2026-12-03、2回目）：** `*DSLOAD` に直した版でも、PrePoMax v3.0.0 が面 `*SURFACE, NAME=TOP, TYPE=ELEMENT`（`要素番号, S2` の160行）を読み込めない。
> 面の中身を要素セット1つ（`TOPE, S2`）にした試し版なら読み込めて、期待値どおりの答えが出た。クラウドのセッションで面の書き方を直してから、もう一度確認する。詳しくは下の「確認の記録」。

## 先にやる：数値の確認をスクリプトで自動化する（画面操作なし）

PrePoMax に付いてくる CalculiX（Windows 版）で、全例題の検証をまとめて回す。
画面を操作しなくても「PrePoMax の中のソルバーでも理論解と合う」ことが数分で確かめられる。

1. PrePoMax のフォルダの中から CalculiX の実行ファイル（`ccx` で始まる `.exe`）を探す。
   見つけた場所はこの下の「確認の記録」に書いておく（2回目からは探さなくてよい）。
   PrePoMax のフォルダ以外（特に研究・インターンのフォルダ）は探さない。
2. PowerShell で実行する（Python 3 が必要）。

```
$env:CCX = "<見つけた ccx の .exe の場所>"
python run_all.py
```

3. 先頭に出る ccx のバージョンと、「N 題中 N 題が合格」の行を、下の「確認の記録」に書く。
   不合格があれば、その例題の出力をそのまま記録する（合わせるためにモデルや許容誤差を変えない）。

## 画面での確認（PrePoMax v3.0.0 で確認済みの手順）

ここは Computer use で PrePoMax を操作する。数値はすでに上で確かめたので、
メニュー名・操作順を README に書くことと、スクリーンショットを撮ることが目的。

1. File → New。Model Space は 3D、Unit System Type は mm, ton, s, °C。
   （File → Open で `.inp` を開くとエラーになる。必ず New → Import。）
2. File → Import で例題の `.inp` を読み込む。
3. 左のツリーで材料・拘束・荷重を開き、README の値と同じか確認する。
4. Analysis → Create → OK、Analysis → Run。Monitor の Results で結果画面へ。
5. 表の値を読む。表面の点は Tools → Query → Vertex/Node、内部の点は History Outputs で読む。
   下面（z = 0）の点は View → Standard Views → Back View で表示する（PrePoMax は y が上下なので、Front View = 上面、Back View = 下面。Back View では x 軸が左向き）。

## 結果の残し方

- 実際のメニュー名・操作順で、その例題の README の PrePoMax 手順の節を書き直す。
- 画面のスクリーンショットを `NN_<名前>/img/` に保存する（個人名・フォルダの場所が写らないように）。
- 値が期待とずれたら、モデルを変えずに、値と PrePoMax・CalculiX のバージョンを下の記録に書く。
- ブランチ `check/NN-prepomax` にコミットする。push・PR 作成はその都度オーナーに確認してから。

## 確認の記録

### 例題01 片持ち梁（2026-12-02）
- PrePoMax **v3.0.0**（同梱 CalculiX **2.22**）で確認。
- U3（先端中心・節点1873）= −0.7956863 mm、S11（中央上面・節点3381）= 30 MPa（.frd では 29.999）。どちらも期待値どおり。
- File → Open で `.inp` を直接開くと「Specified method is not supported」エラー。File → New → Import なら読める。

### 例題02 単純支持梁（2026-12-03）
- PrePoMax **v3.0.0**（同梱 CalculiX **2.22**）で確認。
- U3（中央断面の中心・節点3633）= −0.5039982 mm、S11（x=100 の下面の中心・節点525）= 37.5 MPa（.frd では 37.4988）。どちらも期待値どおり。
- BCs は `*BOUNDARY` の行ごとに4つ（LEFT U1、LEFT U3、RIGHT U3、CORNER U2）として読み込まれた。右の支点の U1 は自由のまま。

### 数値の自動確認（run_all.py）（2026-12-03）
- 同梱の ccx の場所：PrePoMax v3.0.0 のフォルダ内の `Solver\ccx_dynamic.exe`（バージョンは `ccx_dynamic.exe -v` で **Version 2.22**）。
- 1回目：**実行できなかった。** この PC に Python 3 が入っておらず、`python run_all.py` は
  Microsoft Store の仮のコマンド（`AppData\Local\Microsoft\WindowsApps\python.exe`）が反応して `Python` とだけ表示し、終了コード 9009 で終わった。
- 2回目：オーナーが Python **3.12.10** を入れた（`winget install -e --id Python.Python.3.12`）あと、PowerShell で実行した。
  - 先頭の表示：`ccx：…\Solver\ccx_dynamic.exe（Version 2.22）`
  - 結果：**`== 3 題中 3 題が合格 ==`**（終了コード 0）。CalculiX 2.21 で作った期待値と、表示の桁まで同じだった。

| 例題 | 検証ケース | 2.22 の FEM | 差（許容） |
|---|---|---|---|
| 01 | 先端たわみ L=200 / 中央上面応力 / 先端たわみ L=100 / L=300 | 0.7957 mm / 30 MPa / 0.09933 mm / 0.6738 mm | −0.54 % / −0.00 % / −0.67 % / −0.18 %（±1〜2 %） |
| 02 | 中央たわみ L=400 / L/4 下面応力 / 中央たわみ L=200 / L=600 | 0.504 mm / 37.5 MPa / 0.05032 mm / 0.8466 mm | +0.80 % / −0.00 % / +0.64 % / +0.34 %（±2 %） |
| 03 | 中央たわみ L=400 / 中央下面応力 / 中央たわみ L=200 / L=600 | 0.6297 mm / 75.06 MPa / 0.06289 mm / 1.269 mm | +0.76 % / +0.07 % / +0.62 % / +0.30 %（±2 %） |

- 例題03 も、PrePoMax 同梱のソルバーで理論解と合うことは確かめられた（画面での読み込みは下のとおり未完了）。
- Python を入れた直後は、開いていた PowerShell では `python` が古い仮のコマンドのままになることがある。PowerShell を開き直してから実行する。

### 例題03 等分布荷重（2026-12-03、未完了）
- PrePoMax **v3.0.0** で File → New（3D、mm, ton, s, °C）→ File → Import で `uniform_load_half_L400_C3D20R.inp` を読み込んだ。
- 読み込みのログに `Error: Failed to import distributed load: *DLOAD` と `There were errors while importing the file/files.` が出た。
  ログには `481, P2, 0.25` 〜 `509, P2, 0.25` のような要素ごとの圧力の行が並び、途中が「...」で省略されていた（`img/00_import_error_dload.jpg`）。
- 結果：Materials (1)、BCs (3)（Displacement_rotation-1〜3）は読み込まれたが、**Loads は空**（圧力荷重がない）。このままでは U3・S11 を読めないので、解析はしていない。
- モデル（`.inp`・`model.py`）は変えていない。
- 例題01・02の `*CLOAD`（節点ごとの集中荷重）は問題なく読めている。`*DLOAD` の要素番号指定の書き方が PrePoMax の読み込みに合っていないと考えられる。
  （直し方の候補：上面を `*SURFACE`（要素と面番号の組）で定義して `*DSLOAD` で圧力をかける、など。クラウドのセッションで検討する。）

### 例題03 等分布荷重・2回目（2026-12-03、未完了）
- PR #8 で荷重を `*SURFACE` ＋ `*DSLOAD` に直した版（main の 4a656e3）を、PrePoMax **v3.0.0** で File → New（3D、mm, ton, s, °C）→ File → Import で読み込んだ。
- ログに `Error: Failed to import surface  TOP: *SURFACE, NAME=TOP, TYPE=ELEMENT` と `There were errors while importing the file/files.` が出た（`img/01_import_error_surface.jpg`）。
- 結果：Materials (1)・BCs (3) は読み込まれたが、**Surfaces は空、Loads も空**。モデルのツリーは「Model (User Keywords: 1)」となり、
  `*DSLOAD` は PrePoMax の荷重ではなく、Step-1 の中の生のキーワード（Edit CalculiX Keywords で見える）として残った。面 TOP がないので、このままでは解けない。解析はしていない。
- モデル（`.inp`・`model.py`）は変えていない。面の番号（S2）は正しい：要素 481 の S2 の4節点はどれも z = 20（上面）。
- **原因を絞るための試し（リポジトリには入れていない）：** 作業用フォルダに `.inp` の写しを作り、上面の160要素を要素セット `TOPE` にまとめて、
  面を `*SURFACE, NAME=TOP, TYPE=ELEMENT` ＋ `TOPE, S2` の1行にした。それ以外は同じ。
  - 読み込みはエラーなし。Surfaces (1) ができた。Loads は空のままで、`*DSLOAD` は同じく Step-1 の生のキーワードとして残った。
  - Analysis → Create → OK、Analysis → Run で解けた（CalculiX 2.22）。書き出された `Analysis-1.inp` にも `*DSLOAD`・`TOP, P, 0.25` が入っていた。
  - U3（節点 1873）= **−0.6297498 mm**、S11（節点 325、.frd）= **75.0555 MPa**。期待（約 −0.630 mm・約 75.06 MPa）どおり。
- わかったこと：PrePoMax v3.0.0 は、`*SURFACE, TYPE=ELEMENT` の行に**要素番号を直接**書くと読めず、**要素セット名**なら読める。
  直し方の候補：`model.py` で上面の要素を `*ELSET, ELSET=TOPE` にまとめ、面を `TOPE, S2` の1行で定義する。
  なお `*DSLOAD` は PrePoMax の Loads には出ない（生のキーワードのまま）ので、README の手順では「Loads は空、圧力は Edit CalculiX Keywords の *DSLOAD で確かめる」と書く必要がある。
