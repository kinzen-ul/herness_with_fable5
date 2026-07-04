# harness-with-fable5

Claude Code 用のコンテキスト・ハーネスエンジニアリング一式。**Opus 4.8 / 4.6 で、上位モデル(Fable 5)に近い作業品質・精度・自律性・問題対処を引き出す**ことを目的とする。

上位モデルとの差は「指示されなくても勝手にやる良い習慣」に現れる。このハーネスは、その習慣(調査してから動く、代替案を比較する、検証してから完了と言う、途中で止まらない)を、行動契約・スキル・サブエージェント・フックとして明文化し、プロセスで強制する。設計意図の詳細は [docs/harness-design.md](docs/harness-design.md) を参照。

## 構成

```
CLAUDE.md                       行動契約(常時ロード)。タスク規模判定 + 8原則 + Definition of Done
.claude/
  settings.json                 Stop フックの登録
  hooks/stop-selfcheck.sh       終了前セルフチェックを各ターン1回強制するフック
  skills/
    analysis/SKILL.md           /analysis  — 分析用ハーネス(問い固定→分解→反証→確信度つき統合)
    write-doc/SKILL.md          /write-doc — 資料作成用ハーネス(メッセージ設計→執筆→デザイン→読者視点レビュー)
    build/SKILL.md              /build     — コーディング用ハーネス(調査→設計→実装→検証→レビュー)
  agents/
    critic.md                   敵対的レビュアー(成果物を壊しにかかる)
    verifier.md                 動作検証(実行して観察した事実だけを報告)
    doc-reviewer.md             資料レビュアー(想定読者になりきって読む)
docs/
  coding-principles.md          コード品質基準(規約適合、エラー処理、テスト、アンチパターン)
  writing-principles.md         文章品質基準(結論先出し、曖昧語禁止、完了報告の型)
  design-principles.md          デザインルーブリック(階層、色、余白、図解、チェックリスト)
  harness-design.md             このハーネス自体の設計意図と改修ガイド
```

## 導入方法

### 方法1: 対象リポジトリにコピーする(推奨)

**先に導入先の既存ファイルを確認する**(`cp` は同名ファイルを黙って上書きする):

- 既存の `CLAUDE.md` がある場合 → 上書きせず、本ハーネスの内容を追記するか、`docs/` 配下等にコピーして既存 CLAUDE.md から `@docs/harness-charter.md` の形(`@パス` によるインポート)で参照する
- 既存の `.claude/settings.json` がある場合 → 上書きせず、`hooks.Stop` の項目だけ手動でマージする

どちらも存在しない素のリポジトリなら、そのままコピーしてよい:

```bash
cp -rn CLAUDE.md .claude docs /path/to/your-repo/   # -n: 既存ファイルを上書きしない
```

### 方法2: ユーザーグローバルに置く

全プロジェクト共通で効かせたい場合:

1. `CLAUDE.md` の内容を `~/.claude/CLAUDE.md` に追記する
2. `agents/` `skills/` `hooks/` を `~/.claude/` 配下にコピーする
3. `docs/` を `~/.claude/docs/` にコピーし、手順1で追記した CLAUDE.md とスキル内の `docs/...` 参照を `~/.claude/docs/...` に書き換える(書き換えないと参照が空振りする)
4. Stop フックを使う場合は `~/.claude/settings.json` に登録する。このとき `$CLAUDE_PROJECT_DIR` は使えないため、コマンドを絶対パス(`~/.claude/hooks/stop-selfcheck.sh`)に書き換える

手数が多いので、まず方法1で1リポジトリに導入して様子を見ることを推奨する。プロジェクト固有の規約は常にプロジェクト側の CLAUDE.md に書く。

## 使い方

- **普段は何もしなくてよい。** CLAUDE.md の行動契約は常時効いており、分析・資料作成・コーディングのタスクを依頼すると、モデルが該当スキルを自動発動する(description ベースの自動起動)
- 明示的に発動させたい場合は `/analysis` `/write-doc` `/build` を打つ
- 大きな成果物の仕上げに敵対的レビューをかけたい場合: 「critic エージェントにこの diff をレビューさせて」のように指示する

### モデル設定の推奨

- `/model` で Opus を選択する
- 難しいタスクでは拡張思考を有効にする(プロンプトに「よく考えて(think hard)」を含める、または思考モードを有効化)
- 長時間の L 規模タスクは、コンテキスト要約が入っても `WORKPLAN.md` から復帰できる設計になっている

## チューニング

- **Stop フックのコスト**: 各ターンの終了時に1回、追加の推論(セルフチェック)が走る設計(2回目の Stop は素通し、無限ループはしない)。ターンごとにレイテンシと出力トークンが1推論分増えるため、1問1答の軽い使い方やヘッドレス(`claude -p`)のバッチ用途では割に合わないことがある。品質より速度・コストを優先する環境では `.claude/settings.json` の `hooks.Stop` を削除する
- **指示が守られない場合**: CLAUDE.md への追記より先に [docs/harness-design.md](docs/harness-design.md) の改修ガイドラインを読む。CLAUDE.md の肥大はハーネス全体の効きを鈍らせる
- **プロジェクト固有の規約**: 対象リポジトリの CLAUDE.md に追記する(本ハーネスは汎用の下地)
