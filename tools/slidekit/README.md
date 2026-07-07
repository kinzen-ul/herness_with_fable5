# slidekit — スクリプトによる高品質スライド生成

レイアウト・整列・配色を**コードで固定**し、モデル(人間)は**内容だけ**を書くことで、作り手の空間感覚に依存せずスライドのデザイン下限を保証する仕組み。

思考法・手順の本体は [`docs/design/slide-scripting.md`](../../docs/design/slide-scripting.md)。型の定義は [`docs/design/patterns.md`](../../docs/design/patterns.md)。

## 構成

```
slidekit.py         部品ライブラリ(スタイルトークン + textbox/rect/表/マップ/シェブロン/示唆バンド等)
pattern_dense.py    A2型: 高密度エンプラスライド(コンサル/SIer風・1枚モリモリ)
pattern_simple.py   A型:  標準スライド(1メッセージ + 主図解1つ + 補足)
examples/
  dense_devin.py    A2型の実例(Devin競合優位性)
  simple_flow.py    A型の実例(導入ステップ)
```

## 使い方

```bash
pip install python-pptx

# 実例を生成
cd tools/slidekit
python3 examples/dense_devin.py        # → examples/dense_devin.pptx

# 自分のスライドを作る: examples/ をコピーして CONTENT を差し替える
cp examples/dense_devin.py examples/my_slide.py
#   … CONTENT を編集 …
python3 examples/my_slide.py

# 必ずレンダリングして目視検証する(docs/design/slide-scripting.md 手順5)
soffice --headless --convert-to png --outdir /tmp/render examples/my_slide.pptx
```

CONTENT のスキーマは各 `pattern_*.py` の冒頭コメントに定義がある。

## 原則(逸脱しないこと)

- **文言を直す/レイアウトは触らない**: 折返し事故は文言を短くして直す。座標をいじりたくなったら、それは型の改善なので `pattern_*.py` / `slidekit.py` に反映して全スライドに効かせる
- **出所と定性注記は必須**: 部品(footer)が強制する。過大主張・無出所の数字を載せない
- **レンダリング検証必須**: LibreOffice で PNG 化して構造事故(語中改行・はみ出し・重なり)を確認してからコミット。最終の見た目は PowerPoint で開いて確認する前提(フォント代替で数 px ずれる)
- **ブランド適用**: 案件のブランドカラー・フォントは `slidekit.py` 冒頭のトークンを差し替える(1箇所で全体に効く)

## 新パターンの追加

良いページができたらパターン化して資産にする。手順は [`docs/design/slide-scripting.md`](../../docs/design/slide-scripting.md)「パターンを増やすとき」を参照。
