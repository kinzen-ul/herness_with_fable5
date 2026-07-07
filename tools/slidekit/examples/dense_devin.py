# A2 高密度型の実例: Devin 競合優位性(このハーネスで実際に作成・検収された1枚)
# 実行: python3 examples/dense_devin.py → dense_devin.pptx が生成される
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pattern_dense import build

CONTENT = {
    "category": "開発エージェント競合分析",
    "title": "Devin(Cognition)— Claude Code が満たしていない優位領域",
    "note_right": "Anthropic 視点(想定資料)",
    "message": [
        {"t": "Devin の競合優位はモデル性能ではなく“雇える AI エンジニア”としての製品層 — "},
        {"t": "① 常駐・並列の実行環境 ② 組織知の蓄積 ③ 非エンジニアを含む発注動線", "accent": True},
        {"t": " — であり、利用の蓄積とともに強まる乗り換え障壁となっている"},
    ],
    "blocks": [
        {
            "icon": "cloud",
            "head": "常駐・並列の自律実行環境",
            "lead": "ブラウザ/ターミナル/エディタ内蔵のクラウド VM で、長時間タスクを完遂前提に常駐実行",
            "items": [
                "複数セッションの並列運用(タスクを投げて待つ「チーム運用」)が標準の使い方",
                "環境構築済みスナップショットで組織の開発環境を再現・維持",
            ],
            "tag_label": "vs Claude Code",
            "tag": "クラウド実行は追随したが、製品の重心は対話型・開発者主導に残る",
        },
        {
            "icon": "db",
            "head": "組織知が製品内に蓄積(スイッチングコスト)",
            "lead": "Knowledge / Playbook / DeepWiki が組織単位で蓄積・自動適用され、使うほど組織適応が進む",
            "items": [
                "組織ルール(Knowledge)がセッション横断で自動発動、定型作業は Playbook 化",
                "リポジトリ理解を DeepWiki として資産化し、人間の新任にも提供",
            ],
            "tag_label": "vs Claude Code",
            "tag": "CLAUDE.md 等はリポジトリ単位の静的ファイル。組織横断の蓄積・共有 UI を持たない",
        },
        {
            "icon": "chat",
            "head": "「雇える AI エンジニア」の発注動線",
            "lead": "Slack / Jira / Linear からタスクを直接依頼し PR で納品 — 発注者がエンジニアに限定されない",
            "items": [
                "PM・非エンジニアが起票 → 委任 → レビュー依頼まで完結する職務代替 UX",
                "従量制(ACU)+管理コンソールで「工数の購買」として稟議に乗せやすい",
            ],
            "tag_label": "vs Claude Code",
            "tag": "「開発者の道具」のポジション。非開発者からの発注動線は限定的",
        },
    ],
    "map": {
        "title": "ポジショニング(定性・例示)",
        "x_left": "開発者の道具", "x_right": "職務の代替",
        "y_top": "常駐・自律", "y_bottom": "対話・補助",
        "plots": [
            ("GitHub Copilot", 0.16, 0.22, False),
            ("Cursor", 0.30, 0.38, False),
            ("Claude Code", 0.52, 0.60, False),
            ("Devin", 0.84, 0.86, True),
        ],
    },
    "table": {
        "title": "能力別の相対評価",
        "legend": "(●=強い ◐=中 ○=弱い / 定性・例示)",
        "headers": ["評価軸", "Devin", "Claude\nCode", "Copilot"],
        "rows": [
            ["常駐・並列の自律実行環境", "●", "◐", "○"],
            ["組織知の製品内蓄積", "●", "◐", "○"],
            ["非エンジニアの発注動線", "●", "○", "○"],
            ["対話的なコード編集の俊敏さ", "○", "●", "●"],
            ["モデル選択の透明性・自由度", "○", "◐", "●"],
        ],
        "hot_col": 1,
    },
    "implication": "3つの優位はいずれも“利用が蓄積するほど強まる”資産型であり、モデル性能の逆転だけでは自動的に崩れない。対抗の論点は製品層(常駐実行環境・組織知の受け皿・発注動線)の充足に置くべき",
    "source": "Cognition 社公開情報(devin.ai / docs.devin.ai / cognition.ai ブログ)に基づく定性整理。評価記号・プロットは相対的なイメージであり実測値ではない",
    "footer_right": "Confidential — 検討用ドラフト | 1",
}

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dense_devin.pptx")
    build(CONTENT, out)
