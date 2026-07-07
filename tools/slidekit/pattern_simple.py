# パターン: A 標準スライド(1メッセージ+主図解1つ+補足・1枚)
# 対応する型の定義: docs/design/patterns.md「A. 意思決定者向けスライド」
#
# 左 2/3 に主役の図解(chevron / table / map のいずれか1つ)、右 1/3 に補足ポイント。
# 高密度が不要な通常の報告・提案ページはこちらを使う。
#
# CONTENT スキーマ:
# {
#   "category": str, "title": str, "note_right": str,
#   "message": [ {"t": str, "accent": bool}, ... ],
#   "figure": {"kind": "chevron", "title": str,
#              "steps": [{"head": str, "body": str}, ...], "hot_index": int|None}
#           | {"kind": "table", "title": str, "legend": str, "headers": [...],
#              "rows": [[...], ...], "hot_col": int}
#           | {"kind": "map", "title": str, "x_left": str, "x_right": str,
#              "y_top": str, "y_bottom": str, "plots": [(name, fx, fy, hot)]},
#   "points": [ {"head": str, "body": str}, ... ],   # 右カラムの補足(2〜4個)
#   "implication": str | "",   # 空なら示唆バンドなし
#   "source": str, "footer_right": str,
# }
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slidekit import (new_deck, header, message_line, positioning_map, rating_table,
                      chevron_flow, implication_band, footer, textbox, rect, hline,
                      ML, MR, SLIDE_W, INK, SUB, BG, BORDER, ACCENT)
from pptx.util import Pt


def build(c, out_path):
    prs, slide = new_deck()
    header(slide, c["category"], c["title"], c.get("note_right", ""))
    message_line(slide, c["message"])

    FY = 1.5
    FH = 4.7 if c.get("implication") else 5.3
    LX, LW = ML, 8.4
    fig = c["figure"]
    if fig["kind"] == "chevron":
        textbox(slide, LX, FY, LW, 0.24,
                [[{"t": fig["title"], "size": 10.5, "bold": True}]])
        chevron_flow(slide, LX, FY + 0.4, LW, 1.25, fig["steps"], fig.get("hot_index"))
    elif fig["kind"] == "table":
        rating_table(slide, LX, FY, LW, fig["title"], fig.get("legend", ""),
                     fig["headers"], fig["rows"], fig.get("hot_col", 1), row_h=0.36)
    elif fig["kind"] == "map":
        positioning_map(slide, LX, FY, LW, FH - 0.3, fig["title"],
                        fig["x_left"], fig["x_right"], fig["y_top"], fig["y_bottom"],
                        fig["plots"])
    else:
        raise ValueError("figure.kind は chevron / table / map のいずれか")

    # 右カラム: 補足ポイント
    RX = LX + LW + 0.3
    RW = SLIDE_W - MR - RX
    textbox(slide, RX, FY, RW, 0.24, [[{"t": "ポイント", "size": 10.5, "bold": True}]])
    py = FY + 0.34
    for p in c["points"]:
        ph = 0.98
        rect(slide, RX, py, RW, ph, fill=BG, line=BORDER)
        textbox(slide, RX + 0.12, py + 0.09, RW - 0.24, ph - 0.16, [
            [{"t": p["head"], "size": 10, "bold": True, "color": ACCENT}],
            [{"t": p["body"], "size": 9.5, "color": INK}],
        ], line_spacing=1.05)
        py += ph + 0.12

    if c.get("implication"):
        implication_band(slide, "示唆", c["implication"])
    footer(slide, c["source"], c.get("footer_right", "Confidential | 1"))

    prs.save(out_path)
    print("saved:", out_path)
