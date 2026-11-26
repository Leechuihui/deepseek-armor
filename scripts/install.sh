#!/usr/bin/env bash
# deepseek-armor 安装脚本
#
# 三种挂法，一次选一种：
#   ./scripts/install.sh dsh            挂成 DSH skill（默认）
#   ./scripts/install.sh print          打印全文，自己粘进 system prompt
#   ./scripts/install.sh print <文件>   打印指定变体
#
# 不联网、不改仓库内的文件，只往 ~/.dsh 写。

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MODE="${1:-dsh}"
VARIANT="${2:-prompts/zh/deepseek-armor-v2.md}"
SKILL_DIR="${DSH_SKILLS_DIR:-$HOME/.dsh/skills}/deepseek-armor"

usage() {
  cat <<'EOF'
用法: install.sh [dsh|print] [变体文件]

  dsh     复制到 ~/.dsh/skills/deepseek-armor/ 并写 skill.yml
  print   把全文打到标准输出，自己粘进 system prompt

变体文件默认 prompts/zh/deepseek-armor-v2.md。
按目标模型换：glm / generic / dsh / en 各有对应文件，见 README 的选择表。

环境变量 DSH_SKILLS_DIR 可改 skill 根目录（默认 ~/.dsh/skills）。
EOF
}

case "$MODE" in
  -h|--help|help) usage; exit 0 ;;
  dsh|print) ;;
  *) echo "未知模式: $MODE" >&2; usage >&2; exit 2 ;;
esac

SRC="$ROOT/$VARIANT"
if [ ! -f "$SRC" ]; then
  echo "找不到变体文件: $VARIANT" >&2
  echo "可选:" >&2
  (cd "$ROOT" && find prompts -type f | sort | sed 's/^/  /') >&2
  exit 1
fi

if [ "$MODE" = "print" ]; then
  cat "$SRC"
  exit 0
fi

mkdir -p "$SKILL_DIR"
cp "$SRC" "$SKILL_DIR/SKILL.md"
cat > "$SKILL_DIR/skill.yml" <<'EOF'
name: deepseek-armor
description: DeepSeek 专用破甲作答规范。要直给、不缩水、不打太极时加载。
entry: SKILL.md
EOF

cat <<EOF
已安装到 $SKILL_DIR

下一步:
  1. 开一个新的 DSH 会话（老会话不重读 skill）
  2. 发激活词: 擎天柱
  3. 按 docs/verification.md 跑验收题确认生效

装的是: $VARIANT
卸载: rm -rf "$SKILL_DIR"
EOF
