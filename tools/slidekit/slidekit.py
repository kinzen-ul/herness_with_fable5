# slidekit — PPTX スライド生成の部品ライブラリ
#
# 設計思想: レイアウトの座標計算・整列・トークン適用は「コード」が保証し、
# モデル(人間も)は「内容」だけを書く。これによりデザイン品質の下限が
# 作り手の感覚に依存しなくなる。詳細: docs/design/slide-scripting.md
#
# 依存: pip install python-pptx
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

# ---- スタイルトークン(docs/design/process.md §3。案件のブランドに合わせて差し替える) ----
INK = RGBColor(0x1F, 0x24, 0x30)        # 本文
SUB = RGBColor(0x5A, 0x62, 0x72)        # 補助テキスト
BG = RGBColor(0xF4, 0xF5, 0xF7)         # ブロック背景
BORDER = RGBColor(0xD9, 0xDC, 0xE2)     # 罫線
ACCENT = RGBColor(0xC2, 0x54, 0x2C)     # アクセント(1色)
ACCENT_BG = RGBColor(0xFA, 0xEE, 0xE8)  # アクセント淡背景
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREY_DOT = RGBColor(0x9A, 0xA2, 0xAF)   # 図中の非強調要素
FONT = "Meiryo"                          # Windows 実務標準。コンテナ検証時は Noto CJK に自動代替

# スライド外形(16:9)と余白
SLIDE_W, SLIDE_H = 13.333, 7.5
ML = MR = 0.33

# アイコン名 → PowerPoint オートシェイプ(単色アウトラインで使う)
ICONS = {
    "cloud": MSO_SHAPE.CLOUD,            # 環境・インフラ
    "db": MSO_SHAPE.CAN,                 # データ・蓄積
    "chat": MSO_SHAPE.ROUNDED_RECTANGULAR_CALLOUT,  # コミュニケーション・依頼
    "gear": MSO_SHAPE.GEAR_6,            # 処理・自動化
    "bolt": MSO_SHAPE.LIGHTNING_BOLT,    # 速度・効果
    "doc": MSO_SHAPE.FOLDED_CORNER,      # 文書・成果物
    "shield": MSO_SHAPE.PLAQUE,          # 統制・セキュリティ
    "target": MSO_SHAPE.DONUT,           # 目標・KPI
}


def new_deck():
    """16:9 の空プレゼンテーションと空スライドを返す。"""
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    return prs, slide


def set_font(run, size, bold=False, color=INK, name=FONT):
    """欧文・和文(East Asian)の両方にフォントを効かせる。"""
    f = run.font
    f.size = Pt(size); f.bold = bold; f.name = name
    f.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(qn('a:ea'))
    if ea is None:
        ea = rPr.makeelement(qn('a:ea'), {}); rPr.append(ea)
    ea.set('typeface', name)


def textbox(slide, x, y, w, h, lines, anchor=MSO_ANCHOR.TOP, align=PP_ALIGN.LEFT,
            space_after=2, line_spacing=1.0):
    """複数段落・複数ラン対応のテキストボックス。
    lines: [[{"t": str, "size": pt, "bold": bool, "color": RGBColor}, ...], ...]
    """
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, runs in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        for r in runs:
            run = p.add_run(); run.text = r["t"]
            set_font(run, r.get("size", 10.5), r.get("bold", False), r.get("color", INK))
    return tb


def rect(slide, x, y, w, h, fill=None, line=None, line_w=0.75,
         shape=MSO_SHAPE.RECTANGLE):
    """汎用シェイプ。fill/line に None を渡すとその要素なし。"""
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid(); s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line; s.line.width = Pt(line_w)
    s.shadow.inherit = False
    return s


def hline(slide, x, y, w, color=BORDER):
    return rect(slide, x, y, w, 0.012, fill=color, line=None)


def header(slide, category, title, note_right=""):
    """上端: カテゴリ(グレー小)+タイトル(太)+右上注記+区切り線。"""
    textbox(slide, ML, 0.16, 8.5, 0.3, [[
        {"t": category, "size": 10, "color": SUB},
        {"t": "  " + title, "size": 10, "bold": True, "color": SUB},
    ]])
    if note_right:
        textbox(slide, SLIDE_W - MR - 3.6, 0.16, 3.6, 0.3,
                [[{"t": note_right, "size": 9, "color": SUB}]], align=PP_ALIGN.RIGHT)
    hline(slide, ML, 0.46, SLIDE_W - ML - MR)


def message_line(slide, runs, y=0.58, h=0.72):
    """キーメッセージライン(左アクセントバー+太字1〜2行)。1ページ1メッセージの背骨。
    runs: [{"t": str, "accent": bool}, ...]
    """
    rect(slide, ML, y, 0.07, h - 0.06, fill=ACCENT, line=None)
    textbox(slide, ML + 0.18, y, SLIDE_W - ML - MR - 0.2, h, [[
        {"t": r["t"], "size": 13, "bold": True,
         "color": ACCENT if r.get("accent") else INK} for r in runs
    ]], line_spacing=1.15)


def number_circle(slide, x, y, n, d=0.34):
    c = rect(slide, x, y, d, d, fill=ACCENT, line=None, shape=MSO_SHAPE.OVAL)
    tf = c.text_frame; tf.word_wrap = False
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = str(n); set_font(r, 14, True, WHITE)
    return c


def icon(slide, x, y, name, w=0.34, h=0.30):
    return rect(slide, x, y, w, h, fill=None, line=ACCENT, line_w=1.5,
                shape=ICONS.get(name, MSO_SHAPE.DONUT))


def content_block(slide, x, y, w, h, n, icon_name, head, lead, items,
                  tag_label="", tag=""):
    """番号+アイコン+見出し+リード+詳細+(任意の)対比タグ、の情報ブロック。"""
    rect(slide, x, y, w, h, fill=BG, line=BORDER, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    number_circle(slide, x + 0.14, y + 0.14, n)
    icon(slide, x + 0.56, y + 0.16, icon_name)
    lines = [
        [{"t": head, "size": 11.5, "bold": True}],
        [{"t": lead, "size": 10, "color": INK}],
    ]
    for it in items:
        lines.append([{"t": "・" + it, "size": 9.5, "color": SUB}])
    if tag:
        lines.append([
            {"t": (tag_label + ": ") if tag_label else "", "size": 9.5, "bold": True, "color": ACCENT},
            {"t": tag, "size": 9.5, "color": SUB},
        ])
    textbox(slide, x + 1.02, y + 0.12, w - 1.02 - 0.16, h - 0.2, lines,
            space_after=2, line_spacing=1.04)


def positioning_map(slide, x, y, w, h, title, x_left, x_right, y_top, y_bottom, plots):
    """2軸ポジショニングマップ。plots: [(name, fx0-1, fy0-1下→上, hot), ...]"""
    textbox(slide, x, y, w, 0.24, [[{"t": title, "size": 10.5, "bold": True}]])
    mx, my = x + 0.42, y + 0.34
    mw, mh = w - 0.62, h - 0.70
    rect(slide, mx, my, mw, mh, fill=WHITE, line=BORDER)
    hline(slide, mx, my + mh / 2 - 0.006, mw)
    rect(slide, mx + mw / 2 - 0.006, my, 0.012, mh, fill=BORDER, line=None)
    textbox(slide, mx - 0.42, my - 0.02, 0.42, mh, [[{"t": y_top, "size": 8, "color": SUB}]])
    textbox(slide, mx - 0.42, my + mh - 0.22, 0.42, 0.2, [[{"t": y_bottom, "size": 8, "color": SUB}]])
    textbox(slide, mx, my + mh + 0.04, mw / 2, 0.2, [[{"t": "← " + x_left, "size": 8, "color": SUB}]])
    textbox(slide, mx + mw / 2, my + mh + 0.04, mw / 2, 0.2,
            [[{"t": x_right + " →", "size": 8, "color": SUB}]], align=PP_ALIGN.RIGHT)
    for name, fx, fy, hot in plots:
        d = 0.30 if hot else 0.20
        px = mx + fx * mw - d / 2
        py = my + (1 - fy) * mh - d / 2
        rect(slide, px, py, d, d, fill=(ACCENT if hot else GREY_DOT), line=WHITE,
             line_w=1.0, shape=MSO_SHAPE.OVAL)
        textbox(slide, px - 0.55, py + d + 0.01, 1.45, 0.2,
                [[{"t": name, "size": 8.5, "bold": hot, "color": (ACCENT if hot else SUB)}]],
                align=PP_ALIGN.CENTER)


def rating_table(slide, x, y, w, title, legend, headers, rows, hot_col=1,
                 axis_col_w=None, row_h=0.30):
    """●◐○ の相対評価表。hot_col 列の ● のみアクセント色。"""
    textbox(slide, x, y, w, 0.24, [[
        {"t": title + " ", "size": 10.5, "bold": True},
        {"t": legend, "size": 8.5, "color": SUB},
    ]])
    n_rows, n_cols = len(rows) + 1, len(headers)
    col_w = 0.85
    if axis_col_w is None:
        axis_col_w = w - col_w * (n_cols - 1)
    shape = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y + 0.28),
                                   Inches(w), Inches(row_h * n_rows + 0.06))
    tbl = shape.table
    tbl.columns[0].width = Inches(axis_col_w)
    for j in range(1, n_cols):
        tbl.columns[j].width = Inches(col_w)
    data = [headers] + rows
    for r_i in range(n_rows):
        tbl.rows[r_i].height = Inches(row_h if r_i else row_h + 0.04)
        for c_i in range(n_cols):
            cell = tbl.cell(r_i, c_i)
            cell.margin_left = Inches(0.06); cell.margin_right = Inches(0.02)
            cell.margin_top = Inches(0.01); cell.margin_bottom = Inches(0.01)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = INK if r_i == 0 else (WHITE if r_i % 2 else BG)
            tf = cell.text_frame; tf.word_wrap = True
            for k, t in enumerate(str(data[r_i][c_i]).split("\n")):
                p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
                p.alignment = PP_ALIGN.LEFT if c_i == 0 else PP_ALIGN.CENTER
                p.line_spacing = 0.95
                run = p.add_run(); run.text = t
                if r_i == 0:
                    set_font(run, 8.5, True, WHITE)
                elif c_i == 0:
                    set_font(run, 9, False, INK)
                else:
                    hot = (c_i == hot_col and t == "●")
                    set_font(run, 11, hot, ACCENT if hot else SUB)
    return shape


def chevron_flow(slide, x, y, w, h, steps, hot_index=None):
    """横並びシェブロン(ステップ・時系列)。steps: [{"head","body"}]"""
    n = len(steps)
    gap = 0.08
    cw = (w - gap * (n - 1)) / n
    for i, st in enumerate(steps):
        hot = (i == hot_index)
        s = rect(slide, x + i * (cw + gap), y, cw, h,
                 fill=(ACCENT if hot else BG), line=(None if hot else BORDER),
                 shape=MSO_SHAPE.CHEVRON)
        tf = s.text_frame; tf.word_wrap = True
        tf.margin_left = Inches(0.18); tf.margin_right = Inches(0.06)
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
        r = p.add_run(); r.text = st["head"]
        set_font(r, 10, True, WHITE if hot else INK)
        if st.get("body"):
            p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.LEFT; p2.line_spacing = 1.0
            r2 = p2.add_run(); r2.text = st["body"]
            set_font(r2, 8.5, False, WHITE if hot else SUB)


def implication_band(slide, label, text, y=6.52, h=0.50):
    """下部の示唆バンド。"""
    rect(slide, ML, y, SLIDE_W - ML - MR, h, fill=ACCENT_BG, line=None)
    textbox(slide, ML + 0.14, y + 0.06, SLIDE_W - ML - MR - 0.28, h - 0.08, [[
        {"t": label + ": ", "size": 10.5, "bold": True, "color": ACCENT},
        {"t": text, "size": 10.5, "color": INK},
    ]], anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.05)


def footer(slide, source, right_note):
    """出所行+右下注記(機密表記・ページ番号)。"""
    hline(slide, ML, 7.12, SLIDE_W - ML - MR)
    textbox(slide, ML, 7.17, 9.8, 0.26, [[{"t": "出所: " + source, "size": 8, "color": SUB}]])
    textbox(slide, SLIDE_W - MR - 3.0, 7.17, 3.0, 0.26,
            [[{"t": right_note, "size": 8, "color": SUB}]], align=PP_ALIGN.RIGHT)
