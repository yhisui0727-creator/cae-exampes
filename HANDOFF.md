# 引継ぎ書：PrePoMax での確認（ローカルセッション向け）

ルールは `CLAUDE.md` に従う（研究・インターンに触れない、PrePoMax 以外のアプリは操作しない、push・PR はその都度オーナーに確認）。

## 確認待ちリスト

| 例題 | 読み込むファイル | 読む値（場所） | 期待（CalculiX 2.21） |
|---|---|---|---|
| （なし） | | | |

## いつもの手順（PrePoMax v3.0.0 で確認済み）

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
