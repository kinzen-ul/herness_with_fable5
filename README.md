# harness-with-fable5

AIコーディングエージェント（Claude Code / Devin Desktop / GitHub Copilot）用のコンテキスト・ハーネスエンジニアリング一式。**エージェントの作業品質・精度・自律性・問題対処を、プロセスで引き上げる**ことを目的とする。

上位モデルとの差は「指示されなくても勝手にやる良い習慣」に現れる。このハーネスは、その習慣(調査してから動く、代替案を比較する、検証してから完了と言う、途中で止まらない)を、行動契約・スキル・サブエージェント・フックとして明文化し、プロセスで強制する。設計意図の詳細は [docs/agent-base-context/harness-design.md](docs/agent-base-context/harness-design.md) を参照。

## 対応エージェント

| エージェント | 設定ファイル | スキル検出 | 備考 |
|---|---|---|---|
| Claude Code | `CLAUDE.md` + `.claude/` | `.claude/skills/` (native) | スキル・サブエージェント・Stop フック完全対応 |
| GitHub Copilot | `.github/copilot-instructions.md` | `.claude/skills/` (native) | スキル自動発動対応。行動契約 + レビュー手順 |
| Windsurf (Cascade) | `.windsurf/rules/` 等 | `.agents/skills/` (スタブ → `.claude/skills/` 参照) | スキル自動発動対応 |
| Devin Desktop | `.devin/guidelines.md` | 手順書として参照（guidelines.md 内で指示） | 行動契約 + ベースコンテキスト参照 |

すべてのエージェントが `docs/agent-base-context/` 配下の共通ドキュメント（プロセス・ルール・品質ゲート・カタログ）を参照する。

## スキルのマルチエージェント対応

スキル（`build` / `analysis` / `write-doc`）は [Agent Skills open standard](https://agentskills.io/) に準拠した YAML frontmatter + Markdown 形式で記述されている。

```
.claude/skills/          ← マスター定義（全内容を保持）
.agents/skills/          ← スタブ（メタのみ。本文は .claude/skills/ を参照）
```

| エージェント | 検出パス | 方式 |
|---|---|---|
| Claude Code | `.claude/skills/` | ネイティブ。description ベースで自動発動 |
| GitHub Copilot | `.claude/skills/` | ネイティブ対応（`.github/skills`, `.claude/skills`, `.agents/skills` を走査） |
| Windsurf (Cascade) | `.agents/skills/` | ネイティブ対応。スタブ経由で `.claude/skills/` の本文を読み込む |
| Devin Desktop | — | スキル機構なし。`.devin/guidelines.md` 内で手順書パスを明示参照 |

**保守ルール**: スキルの内容を変更する場合は `.claude/skills/` のマスターのみを編集する。`.agents/skills/` はメタデータ（name, description）と参照指示のみで、本文を持たない。

## 構成

```
CLAUDE.md                       Claude Code 用行動契約（常時ロード）
.claude/
  settings.json                 Stop フックの登録
  hooks/stop-selfcheck.sh       終了前セルフチェックを各ターン1回強制するフック
  skills/                       スキル定義（マスター）
    analysis/SKILL.md           /analysis  — 分析用ハーネス(問い固定→分解→反証→確信度つき統合)
    write-doc/SKILL.md          /write-doc — 資料作成用ハーネス(メッセージ設計→執筆→デザイン→読者視点レビュー)
    build/SKILL.md              /build     — コーディング用ハーネス(調査→設計→実装→検証→レビュー)
  agents/
    critic.md                   敵対的レビュアー(成果物を壊しにかかる)
    verifier.md                 動作検証(実行して観察した事実だけを報告)
    doc-reviewer.md             資料レビュアー(想定読者になりきって読む)
.agents/
  skills/                       AgentSkills 互換レイヤー（スタブ。メタのみ保持、本文は .claude/skills/ を参照）
    build/SKILL.md
    analysis/SKILL.md
    write-doc/SKILL.md
.devin/
  guidelines.md                 Devin Desktop 用行動契約
.github/
  copilot-instructions.md       GitHub Copilot 用行動契約
docs/
  agent-base-context/           全エージェント共通のベースコンテキスト
    harness-design.md             このハーネス自体の設計意図と改修ガイド
    coding/                       コーディングの深掘り(4ファイル)
      process.md                    詳細プロセス(タスクタイプ判定、調査→設計→実装→検証)
      rules.md                      実行ルール(規約適合、エラー処理、テスト、変更安全性)
      quality-gates.md              品質ゲート(着手前・コミット前・完了前)
      debugging.md                  根本原因分析プレイブック(再現→最小化→仮説→検証→横展開)
    analysis/                     分析の深掘り(4ファイル)
      process.md                    詳細プロセス(分析タイプ判定、データ理解、反証パス運用)
      rules.md                      実行ルール(数値の扱い、再現性、解釈の規律)
      quality-gates.md              品質ゲート(問い固定・データ理解後・反証・完了前)
      pitfalls.md                   バイアス・誤謬カタログ12種(検出法と対処つき)
    writing/                      資料作成の深掘り(4ファイル)
      process.md                    詳細プロセス(メッセージ設計、執筆、推敲、読者視点レビュー)
      rules.md                      実行ルール(結論先出し、曖昧語禁止、完了報告の型)
      quality-gates.md              品質ゲート(執筆前・執筆後・完了前)
      templates.md                  資料タイプ別テンプレ(提案書、報告書、設計書、議事メモ等)
    design/                       デザインの深掘り(4ファイル)
      process.md                    詳細プロセス(要件→情報設計→スタイルトークン→実装→検証)
      rules.md                      ルーブリック(階層、色、余白、図解、チェックリスト)
      quality-gates.md              品質ゲート(実装前・実装後・完了前)
      patterns.md                   成果物タイプ別の型(スライド、ダッシュボード、レポート、UI)
```

各ドメインは同一構成(process / rules / quality-gates / カタログ)。スキルが「何をやるか」、docs/agent-base-context が「どうやるか」を分担し、必要になったフェーズでだけ読む(コンテキストを常時圧迫しない)。

## 導入方法

### 方法1: 対象リポジトリにコピーする(推奨)

**先に導入先の既存ファイルを確認する**(`cp` は同名ファイルを黙って上書きする):

- 既存の `CLAUDE.md` がある場合 → 上書きせず、本ハーネスの内容を追記するか、`docs/` 配下等にコピーして既存 CLAUDE.md から `@docs/harness-charter.md` の形(`@パス` によるインポート)で参照する
- 既存の `.claude/settings.json` がある場合 → 上書きせず、`hooks.Stop` の項目だけ手動でマージする
- 既存の `.devin/guidelines.md` がある場合 → 上書きせず、内容をマージする
- 既存の `.github/copilot-instructions.md` がある場合 → 上書きせず、内容をマージする

どちらも存在しない素のリポジトリなら、そのままコピーしてよい:

```bash
cp -rn CLAUDE.md .claude .agents .devin .github docs /path/to/your-repo/   # -n: 既存ファイルを上書きしない
```



### 方法2: Claude Code のユーザーグローバルに置く

全プロジェクト共通で効かせたい場合（Claude Code 向け）:

1. `CLAUDE.md` の内容を `~/.claude/CLAUDE.md` に追記する
2. `agents/` `skills/` `hooks/` を `~/.claude/` 配下にコピーする
3. `docs/` を `~/.claude/docs/` にコピーし、手順1で追記した CLAUDE.md とスキル内の `docs/agent-base-context/...` 参照を `~/.claude/docs/agent-base-context/...` に書き換える（書き換えないと参照が空振りする）
4. Stop フックを使う場合は `~/.claude/settings.json` に登録する。このとき `$CLAUDE_PROJECT_DIR` は使えないため、コマンドを絶対パス(`~/.claude/hooks/stop-selfcheck.sh`)に書き換える

手数が多いので、まず方法1で1リポジトリに導入して様子を見ることを推奨する。プロジェクト固有の規約は常にプロジェクト側の CLAUDE.md に書く。

## 使い方

### Claude Code

- **普段は何もしなくてよい。** CLAUDE.md の行動契約は常時効いており、分析・資料作成・コーディングのタスクを依頼すると、モデルが該当スキルを自動発動する(description ベースの自動起動)
- 明示的に発動させたい場合は `/analysis` `/write-doc` `/build` を打つ
- 大きな成果物の仕上げに敵対的レビューをかけたい場合: 「critic エージェントにこの diff をレビューさせて」のように指示する

### GitHub Copilot / Windsurf (Cascade)

- `.claude/skills/`（Copilot）/ `.agents/skills/`（Windsurf）のスキルが description ベースで自動発動する。タスクに応じたスキルが自動的に呼び出される
- `.github/copilot-instructions.md` が行動契約として自動ロードされ、8原則・レビュー手順・終了前チェックが適用される
- Windsurf では `.windsurf/rules/` に追加ルールを置くことも可能
- サブエージェント委譲は不可のため、セルフレビュー（行動契約に組み込み済み）で代替

### Devin Desktop

- `.devin/guidelines.md` が行動契約として自動ロードされる
- スキルのネイティブ検出機構がないため、guidelines.md 内の「タスク別プロセス」セクションでスキルファイルのパスを明示参照し、読んでから作業するよう指示している
- サブエージェント・Stop フックの代替として、レビュー手順と終了前チェックを行動契約に直接組み込み済み

### モデル設定の推奨（Claude Code）

- `/model` で Opus を選択する
- 難しいタスクでは拡張思考を有効にする(プロンプトに「よく考えて(think hard)」を含める、または思考モードを有効化)
- 長時間の L 規模タスクは、コンテキスト要約が入っても `WORKPLAN.md` から復帰できる設計になっている

## チューニング

- **Stop フックのコスト**（Claude Code 専用）: 各ターンの終了時に1回、追加の推論(セルフチェック)が走る設計(2回目の Stop は素通し、無限ループはしない)。ターンごとにレイテンシと出力トークンが1推論分増えるため、1問1答の軽い使い方やヘッドレス(`claude -p`)のバッチ用途では割に合わないことがある。品質より速度・コストを優先する環境では `.claude/settings.json` の `hooks.Stop` を削除する
- **指示が守られない場合**: CLAUDE.md への追記より先に [docs/agent-base-context/harness-design.md](docs/agent-base-context/harness-design.md) の改修ガイドラインを読む。CLAUDE.md の肥大はハーネス全体の効きを鈍らせる
- **プロジェクト固有の規約**: 対象リポジトリの CLAUDE.md（または各エージェントの設定ファイル）に追記する（本ハーネスは汎用の下地）
