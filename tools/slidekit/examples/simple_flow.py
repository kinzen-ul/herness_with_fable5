# A 標準型の実例: 導入ステップの説明ページ(chevron 図解)
# 実行: python3 examples/simple_flow.py → simple_flow.pptx が生成される
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pattern_simple import build

CONTENT = {
    "category": "エージェントハーネス導入計画",
    "title": "導入の進め方",
    "note_right": "社内検討資料(例)",
    "message": [
        {"t": "導入は "},
        {"t": "「1リポジトリで実測 → 品質ゲートをチューニング → apm で全社展開」", "accent": True},
        {"t": " の3段階で進める — 初期投資は第1段の2週間のみで、以降は自動更新に乗る"},
    ],
    "figure": {
        "kind": "chevron",
        "title": "導入ステップ(全体 約6週間)",
        "steps": [
            {"head": "1. パイロット", "body": "対象1リポジトリに copy 導入。実タスクで品質・工数を計測(2週)"},
            {"head": "2. チューニング", "body": "守られない指示をゲート化/削除。組織規約を追記(2週)"},
            {"head": "3. 全社展開", "body": "apm パッケージ化して展開。以降 apm update で追従(2週)"},
        ],
        "hot_index": 0,
    },
    "points": [
        {"head": "いま決めること", "body": "パイロット対象のリポジトリ1つと評価担当者のアサイン"},
        {"head": "費用", "body": "追加ライセンス費用なし(既存のエージェント利用枠内で運用)"},
        {"head": "リスク", "body": "効果が確認できなければ第1段で撤退可能(導入物はディレクトリ1つ)"},
    ],
    "implication": "第1段の開始判断のみ、本日ご承認いただきたい",
    "source": "社内検討(工数・期間は概算)",
    "footer_right": "社内限り | 1",
}

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "simple_flow.pptx")
    build(CONTENT, out)
