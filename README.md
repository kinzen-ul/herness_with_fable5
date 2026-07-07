# herness-with-fable5

コーディングエージェントの作業品質を上位モデル(Fable 5)並みに引き上げるための、**ツール中立のコンテキスト・ハーネス一式**。Claude Code / Devin / GitHub Copilot / Cursor など [AGENTS.md 標準](https://agents.md/)を読むエージェントすべてで機能する。

上位モデルとの差は「指示されなくても勝手にやる良い習慣」に現れる。このハーネスは、その習慣(調査してから動く、代替案を比較する、検証してから完了と言う、途中で止まらない)を、行動憲章・プロセス・品質ゲートとして明文化し、プロセスで強制する。設計意図は [docs/harness-design.md](docs/harness-design.md) を参照。

## 構成

```
AGENTS.md                     行動憲章の正本(ツール中立)。全エージェントが読む入口
CLAUDE.md                     Claude Code 向けアダプタ(憲章を取り込み + スキル/エージェント/フックで増強)
apm.yml / .apm/               apm(Agent Package Manager)パッケージ定義とプリミティブ(機械生成)
docs/                         深掘り資料。全ドメイン同一構成:
  coding/    analysis/    writing/    design/
    process.md                  詳細プロセス(どうやるか)
    rules.md                    実行ルール(must / must-not)
    quality-gates.md            品質ゲート(証拠つきチェックリスト)
    <カタログ>                  debugging.md / pitfalls.md / templates.md / patterns.md
  harness-design.md           ハーネス自体の設計意図と改修ガイド
.claude/                      Claude Code 用実装(スキル3本・サブエージェント3体・Stopフック)
.agents/skills/               クロスツールの Agent Skills(Codex 等が読む収束パス。.claude/skills から機械生成)
.github/copilot-instructions.md  旧 Copilot 用アダプタの実配置(本リポジトリを直接使う場合に有効)
adapters/
  copilot/                    旧 Copilot 用 .github/copilot-instructions.md(新版は AGENTS.md を直接読む)
  devin/                      Devin の Knowledge に登録するテキスト
  github/                     PR テンプレート + 検証ゲート Actions(エージェント非依存の品質強制)
tools/
  install.sh                  copy / submodule 導入スクリプト
  build-apm.sh                .apm/ プリミティブの再生成(正本を編集したら実行)
  slidekit/                   PPTX スライドのスクリプト生成キット(部品 + パターン + 実例)
```

## 作業リポジトリへの導入

### 方法A: apm(推奨 — 汚染最小・更新可能)

[apm](https://github.com/microsoft/apm)(Microsoft の Agent Package Manager)を使うと、依存は gitignore 済みの `apm_modules/` に入り、更新は `apm update` 一発になる。

```bash
# 作業リポジトリで(apm 未導入なら: pip install apm-cli など)
apm init --yes                                  # apm.yml がなければ
apm install kinzen-ul/herness_with_fable5       # 憲章・スキル・エージェントが各ツールへコンパイル配置される
# 更新: apm update --yes
```

- リポジトリに入るのはコンパイル生成物(AGENTS.md 等)のみ。ハーネス本体と深掘り資料は `apm_modules/kinzen-ul/herness_with_fable5/` に置かれ、案件のファイルと混ざらない
- チームメンバーは clone 後に `apm install` すれば同一構成が再現される

### 方法B: インストーラでコピー(apm を使わない場合)

```bash
# 本リポジトリを任意の場所に clone した上で、作業リポジトリのルートで:
bash /path/to/herness_with_fable5/tools/install.sh \
  --source /path/to/herness_with_fable5 \
  [--claude] [--copilot] [--ci]
```

- `AGENTS.md` がルートに、深掘り資料が **`docs/agent-harness/`** に置かれる(案件のドキュメントと親ディレクトリで分離)
- `--claude`: `.claude/`(スキル・エージェント・フック)も導入。`--skills`: クロスツール Agent Skills(`.agents/skills/`)。`--copilot`: 旧 Copilot 用アダプタ。`--ci`: PR テンプレ + 検証ゲート Actions
- 更新: 同コマンドに `--update` を付けて再実行

### 方法C: git submodule

```bash
bash /path/to/herness_with_fable5/tools/install.sh \
  --mode submodule --source <本リポジトリの Git URL>
```

- 本体は `agent-harness/`(submodule)にマウントされ、作業リポジトリへの追加は AGENTS.md + .gitmodules + gitlink のみ
- 注意: clone 時に `--recursive` が必要。**クラウド実行型エージェントの環境によっては submodule を取得しないことがある**ため、その環境で使うなら方法A/Bを推奨

### ツール別の補足

| ツール | 対応 |
|---|---|
| Claude Code | AGENTS.md を読む。`--claude` 導入(または apm)でスキル・サブエージェント・Stopフックの増強が有効になる。既存 CLAUDE.md があるリポジトリでは `@AGENTS.md` を1行追記 |
| GitHub Copilot | AGENTS.md をネイティブに読む。旧バージョンは `--copilot` のアダプタで対応。組織全体に効かせたい場合は organization custom instructions に `adapters/devin/knowledge.md` 相当の要約を登録 |
| Devin | AGENTS.md をネイティブに読む。リポジトリ非依存で効かせたい場合は `adapters/devin/knowledge.md` を Knowledge に登録 |
| Cursor / Codex / Windsurf 等 | AGENTS.md をネイティブに読む(追加設定不要) |

### エージェント非依存の品質強制(推奨)

フック等の強制機構はツールごとに有無が違うため、**成果物側(PR)でのゲート**を併用する: `--ci`(または `adapters/github/` を手動コピー)で、PR 本文に「検証」セクションがないとチェックが落ちるようになる。どのエージェントが作った PR でも検証報告が強制される。

## 使い方

- 導入すれば普段は何もしなくてよい。エージェントは AGENTS.md の憲章(規模判定 → 該当ドメインの process.md → 品質ゲート → 完了報告の型)に従う
- Claude Code では `/build` `/analysis` `/write-doc` スキルが自動発動し、L規模のレビューは critic / verifier / doc-reviewer サブエージェントに委譲される

## ハーネス自体の改修

- 正本は `AGENTS.md` と `docs/`。**`.apm/` は機械生成物なので直接編集せず**、正本を直してから `bash tools/build-apm.sh` で再生成してコミットする
- 指示が守られない場合は [docs/harness-design.md](docs/harness-design.md) の改修ガイドライン(強調を足すのではなくフック化・ゲート化 or 削除)に従う
- Stop フック(Claude Code のみ)は各ターン終了時に追加推論1回分のコストを課す。速度優先の環境では `.claude/settings.json` の `hooks.Stop` を削除する
