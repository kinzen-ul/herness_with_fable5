# パターン: A2 高密度エンプラスライド(コンサル/SIer型・1枚)
# 対応する型の定義: docs/design/patterns.md「A2. 高密度エンプラスライド」
#
# 使い方: CONTENT を差し替えたスクリプト(examples/ 参照)から build(CONTENT, out) を呼ぶ。
# レイアウト・整列・配色はこのファイルが保証する。内容だけを書くこと。
#
# CONTENT スキーマ:
# {
#   "category": str,            # ヘッダ左のカテゴリ(例「開発エージェント競合分析」)
#   "title": str,               # ヘッダのタイトル(テーマ)
#   "note_right": str,          # 右上注記(例「◯◯視点(想定資料)」)
#   "message": [ {"t": str, "accent": bool}, ... ],   # キーメッセージ(①②③をaccentで)
#   "blocks": [  # ちょうど3個。①②③はメッセージラインの番号と対応させる
#     {"icon": "cloud|db|chat|gear|bolt|doc|shield|target",
#      "head": str, "lead": str, "items": [str, str],
#      "tag_label": str, "tag": str},   # 対比行(不要なら tag="" )
#   ],
#   "map": {"title": str, "x_left": str, "x_right": str, "y_top": str, "y_bottom": str,
#           "plots": [(name, fx0-1, fy0-1, hot), ...]},
#   "table": {"title": str, "legend": str, "headers": [str,...],
#             "rows": [[axis, "●|◐|○", ...], ...], "hot_col": 1},
#   "implication": str,         # 下部示唆(「だから何か」)
#   "source": str,              # 出所(必須。定性評価なら「例示」と明記)
#   "footer_right": str,
# }
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slidekit import (new_deck, header, message_line, content_block, positioning_map,
                      rating_table, implication_band, footer, ML, MR, SLIDE_W)


def build(c, out_path):
    assert len(c["blocks"]) == 3, "A2型の左カラムはブロック3個で設計されている(増減は型の再設計)"
    prs, slide = new_deck()

    header(slide, c["category"], c["title"], c.get("note_right", ""))
    message_line(slide, c["message"])

    # 左カラム: 番号ブロック×3
    LX, LW = ML, 6.62
    BY0, BH, GAP = 1.42, 1.56, 0.12
    for i, b in enumerate(c["blocks"]):
        content_block(slide, LX, BY0 + i * (BH + GAP), LW, BH, i + 1,
                      b["icon"], b["head"], b["lead"], b["items"],
                      b.get("tag_label", ""), b.get("tag", ""))

    # 右カラム: ポジショニングマップ + 相対評価表
    RX = LX + LW + 0.24
    RW = SLIDE_W - MR - RX
    m = c["map"]
    positioning_map(slide, RX, 1.42, RW, 2.62, m["title"],
                    m["x_left"], m["x_right"], m["y_top"], m["y_bottom"], m["plots"])
    t = c["table"]
    rating_table(slide, RX, 4.20, RW, t["title"], t["legend"],
                 t["headers"], t["rows"], t.get("hot_col", 1))

    implication_band(slide, "示唆", c["implication"])
    footer(slide, c["source"], c.get("footer_right", "Confidential | 1"))

    prs.save(out_path)
    print("saved:", out_path)
