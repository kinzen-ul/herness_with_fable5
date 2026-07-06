#!/bin/bash
# .apm/ 配下のプリミティブを正本(AGENTS.md / .claude/)から機械生成する。
# 正本を編集したらこのスクリプトを再実行してコミットする(手で .apm/ を編集しない)。
#
# 生成物:
#   .apm/instructions/harness-charter.instructions.md  ← AGENTS.md(docsパスを apm_modules 配下に書き換え)
#   .apm/agents/*.agent.md                             ← .claude/agents/*.md(同上)
#   .apm/skills/<name>/SKILL.md                        ← .claude/skills/*/SKILL.md(同上)
set -euo pipefail
cd "$(dirname "$0")/.."

# 消費側リポジトリから見た本パッケージの docs/ の位置
PKG_PREFIX="apm_modules/kinzen-ul/herness_with_fable5/"

rewrite() { # stdin → stdout: docs/ 参照をパッケージ配下パスへ
  sed -e "s|\`docs/|\`${PKG_PREFIX}docs/|g" \
      -e "s|(docs/|(${PKG_PREFIX}docs/|g" \
      -e "s| docs/| ${PKG_PREFIX}docs/|g"
}

rm -rf .apm
mkdir -p .apm/instructions .apm/agents

# 1) 憲章 → instructions(消費側の AGENTS.md にコンパイルされる)
{
  cat <<'EOF'
---
description: 作業品質・精度・自律性・問題対処を担保する行動憲章(高精度モード)
applyTo: "**"
---

# 作業憲章 — 高精度モード
EOF
  # 冒頭のパス読み替え注記は生成時に解決済みのため差し替える
  tail -n +2 AGENTS.md \
    | sed 's|^> 深掘り資料のパスは本書では.*$|> 深掘り資料は本パッケージ(apm_modules/kinzen-ul/herness_with_fable5/)配下にインストールされている。|' \
    | rewrite
} > .apm/instructions/harness-charter.instructions.md

# 2) サブエージェント → .agent.md
for f in .claude/agents/*.md; do
  name="$(basename "$f" .md)"
  rewrite < "$f" > ".apm/agents/${name}.agent.md"
done

# 3) スキル → SKILL.md(Agent Skills 標準)
for d in .claude/skills/*/; do
  name="$(basename "$d")"
  mkdir -p ".apm/skills/${name}"
  rewrite < "${d}SKILL.md" > ".apm/skills/${name}/SKILL.md"
done

# 4) クロスツールのスキル置き場 .agents/skills/(Codex 等が読む収束パス)。
#    本リポジトリを直接クローンして使うエージェント向けなので、docs/ 参照は書き換えない
rm -rf .agents
for d in .claude/skills/*/; do
  name="$(basename "$d")"
  mkdir -p ".agents/skills/${name}"
  cp "${d}SKILL.md" ".agents/skills/${name}/SKILL.md"
done

echo "生成完了:"
find .apm .agents -type f | sort
