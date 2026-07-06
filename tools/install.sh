#!/bin/bash
# ハーネスを作業リポジトリへ導入する(apm を使わない環境向け)。
#
# 使い方(作業リポジトリのルートで実行):
#   curl 等で取得した本リポジトリのローカルパスを SOURCE に指定する。
#
#   bash tools/install.sh --source /path/to/herness_with_fable5 [オプション]
#
# モード:
#   --mode copy       (デフォルト) AGENTS.md と docs/ をコピーする。
#                     深掘り資料は docs/agent-harness/ に置かれ、案件のドキュメントと混ざらない
#   --mode submodule  本リポジトリを git submodule として agent-harness/ にマウントする
#                     (--source には Git URL を指定)
#
# オプション:
#   --dest <dir>      深掘り資料の配置先。copy: docs/agent-harness / submodule: agent-harness
#   --claude          .claude/(スキル・エージェント・フック)も導入する(Claude Code 用)
#   --skills          .agents/skills/(クロスツールの Agent Skills。Codex 等が読む)も導入する
#   --copilot         .github/copilot-instructions.md を生成する(AGENTS.md 非対応の旧 Copilot 用)
#   --ci              PR テンプレートと検証ゲート用 GitHub Actions を導入する
#   --update          再導入(copy: 上書きコピー / submodule: リモート追従)
set -euo pipefail

MODE="copy"; SOURCE=""; DEST=""; WITH_CLAUDE=0; WITH_SKILLS=0; WITH_COPILOT=0; WITH_CI=0; UPDATE=0
while [ $# -gt 0 ]; do
  case "$1" in
    --mode) MODE="$2"; shift 2;;
    --source) SOURCE="$2"; shift 2;;
    --dest) DEST="$2"; shift 2;;
    --claude) WITH_CLAUDE=1; shift;;
    --skills) WITH_SKILLS=1; shift;;
    --copilot) WITH_COPILOT=1; shift;;
    --ci) WITH_CI=1; shift;;
    --update) UPDATE=1; shift;;
    *) echo "不明な引数: $1" >&2; exit 1;;
  esac
done

[ -n "$SOURCE" ] || { echo "--source を指定すること(ハーネスリポジトリのパスまたは Git URL)" >&2; exit 1; }
[ -d .git ] || { echo "作業リポジトリのルートで実行すること(.git が見つからない)" >&2; exit 1; }

# ポータブルなインプレース sed(macOS の BSD sed は -i の扱いが GNU と異なるため使わない)
sed_inplace() {
  local f="$1"; shift
  sed "$@" "$f" > "$f.__tmp__" && mv "$f.__tmp__" "$f"
}

# AGENTS.md 内の docs/ 参照を実配置に書き換えて配置する
emit_agents_md() { # $1 = docs の実プレフィックス(例: docs/agent-harness/)
  local prefix="$1" src="$2"
  if [ -e AGENTS.md ] && [ "$UPDATE" -eq 0 ] && ! grep -q '作業憲章 — 高精度モード' AGENTS.md; then
    echo "既存の AGENTS.md があるため上書きしない。手動で統合すること: ハーネス憲章は $src" >&2
    return 0
  fi
  sed -e "s|\`docs/|\`${prefix}|g" -e "s|(docs/|(${prefix}|g" -e "s| docs/| ${prefix}|g" \
      -e "s|^> 深掘り資料のパスは本書では.*$|> 深掘り資料は ${prefix} 配下にある。|" \
      "$src" > AGENTS.md
  echo "AGENTS.md を配置した(docs 参照先: ${prefix})"
}

case "$MODE" in
  copy)
    DEST="${DEST:-docs/agent-harness}"
    [ -d "$SOURCE/docs" ] || { echo "--source が不正(docs/ が見つからない): $SOURCE" >&2; exit 1; }
    mkdir -p "$DEST"
    cp -r "$SOURCE/docs/." "$DEST/"
    # コピーした資料内の相互参照(docs/◯◯)も実配置に合わせる
    find "$DEST" -name '*.md' | while IFS= read -r f; do
      sed_inplace "$f" -e "s|\`docs/|\`${DEST}/|g" -e "s|(docs/|(${DEST}/|g" -e "s| docs/| ${DEST}/|g"
    done
    emit_agents_md "${DEST}/" "$SOURCE/AGENTS.md"
    echo "ハーネス資料を ${DEST}/ に配置した(更新は --update 付きで再実行)"
    ;;
  submodule)
    DEST="${DEST:-agent-harness}"
    GIT_CFG=""
    if [ -d "$SOURCE" ]; then
      # ローカルパスを submodule 化するのは検証用途のみ(他の人が clone しても解決できない)
      echo "警告: ローカルパスの submodule は検証用。実運用では Git URL を指定すること" >&2
      GIT_CFG="-c protocol.file.allow=always"
    fi
    # shellcheck disable=SC2086  # GIT_CFG は意図的に単語分割する(空なら消える)
    if [ "$UPDATE" -eq 1 ]; then
      git $GIT_CFG submodule update --remote "$DEST"
    else
      git $GIT_CFG submodule add "$SOURCE" "$DEST"
      git $GIT_CFG submodule update --init "$DEST"
    fi
    emit_agents_md "${DEST}/docs/" "$DEST/AGENTS.md"
    echo "submodule を ${DEST}/ にマウントした(クローン時は --recursive が必要な点に注意)"
    ;;
  *) echo "不明なモード: $MODE" >&2; exit 1;;
esac

SRC_ROOT="$SOURCE"; [ "$MODE" = submodule ] && SRC_ROOT="$DEST"

if [ "$WITH_CLAUDE" -eq 1 ]; then
  mkdir -p .claude
  cp -r "$SRC_ROOT/.claude/." .claude/
  # スキル・エージェント内の docs/ 参照を実配置へ
  PREFIX="${DEST}/"; [ "$MODE" = submodule ] && PREFIX="${DEST}/docs/"
  find .claude -name '*.md' | while IFS= read -r f; do
    sed_inplace "$f" -e "s|\`docs/|\`${PREFIX}|g" -e "s|(docs/|(${PREFIX}|g" -e "s| docs/| ${PREFIX}|g"
  done
  chmod +x .claude/hooks/*.sh 2>/dev/null || true
  echo ".claude/(スキル・エージェント・フック)を導入した"
fi

if [ "$WITH_SKILLS" -eq 1 ]; then
  mkdir -p .agents
  cp -r "$SRC_ROOT/.agents/." .agents/
  PREFIX="${DEST}/"; [ "$MODE" = submodule ] && PREFIX="${DEST}/docs/"
  find .agents -name '*.md' | while IFS= read -r f; do
    sed_inplace "$f" -e "s|\`docs/|\`${PREFIX}|g" -e "s|(docs/|(${PREFIX}|g" -e "s| docs/| ${PREFIX}|g"
  done
  echo ".agents/skills/(クロスツール Agent Skills)を導入した"
fi

if [ "$WITH_COPILOT" -eq 1 ]; then
  mkdir -p .github
  if [ -e .github/copilot-instructions.md ]; then
    echo "既存の .github/copilot-instructions.md があるため上書きしない" >&2
  else
    cp "$SRC_ROOT/adapters/copilot/copilot-instructions.md" .github/copilot-instructions.md
    echo ".github/copilot-instructions.md を配置した"
  fi
fi

if [ "$WITH_CI" -eq 1 ]; then
  mkdir -p .github/workflows
  [ -e .github/pull_request_template.md ] || cp "$SRC_ROOT/adapters/github/pull_request_template.md" .github/pull_request_template.md
  [ -e .github/workflows/harness-gate.yml ] || cp "$SRC_ROOT/adapters/github/harness-gate.yml" .github/workflows/harness-gate.yml
  echo "PR テンプレートと検証ゲート(GitHub Actions)を導入した"
fi

echo "完了。エージェントに AGENTS.md が読まれることを確認すること(Claude Code は CLAUDE.md がある場合そちらが優先されるため、必要なら CLAUDE.md に '@AGENTS.md' を追記する)"
