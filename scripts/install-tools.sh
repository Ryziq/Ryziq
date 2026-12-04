#!/usr/bin/env bash
# Install the GitHub tools saved in this repo.
#
#   bash scripts/install-tools.sh            # everything below
#   bash scripts/install-tools.sh desktop    # agent-desktop CLI only
#   bash scripts/install-tools.sh craft      # Craft Anything CLI only (Rust build, ~10 min)
#   bash scripts/install-tools.sh skills     # refresh the skills in .claude/skills from GitHub
#
# Tools:
#   humanizer      https://github.com/blader/humanizer           (skill, already in .claude/skills)
#   agent-desktop  https://github.com/vercel-labs/agent-desktop  (CLI + skill)
#   craft-anything https://github.com/storytold/craft-anything   (CLI, built from source)
#   OpenMausBot    https://github.com/milind-soni/OpenMausBot    (desktop app: install on your PC)
#   Filee          https://github.com/KnifeLemon/Filee           (desktop app: install on your PC)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
what="${1:-all}"

install_desktop() {
  echo "==> agent-desktop"
  npm install -g agent-desktop
  agent-desktop --version
}

install_craft() {
  echo "==> craft-anything-cli (cargo build, takes a while)"
  cargo install --locked --git https://github.com/storytold/craft-anything craft-anything-cli
  craft-anything-cli --version
}

refresh_skills() {
  echo "==> refreshing skills from GitHub"
  tmp="$(mktemp -d)"
  git clone -q --depth 1 https://github.com/blader/humanizer.git "$tmp/humanizer"
  git clone -q --depth 1 https://github.com/vercel-labs/agent-desktop.git "$tmp/agent-desktop"
  mkdir -p "$ROOT/.claude/skills/humanizer"
  cp "$tmp/humanizer/SKILL.md" "$tmp/humanizer/LICENSE" "$ROOT/.claude/skills/humanizer/"
  for s in agent-desktop agent-desktop-linux; do
    mkdir -p "$ROOT/.claude/skills/$s"
    cp "$tmp/agent-desktop/skills/$s/SKILL.md" "$ROOT/.claude/skills/$s/"
    cp "$tmp/agent-desktop/LICENSE" "$ROOT/.claude/skills/$s/"
  done
  rm -rf "$tmp"
}

case "$what" in
  desktop) install_desktop ;;
  craft)   install_craft ;;
  skills)  refresh_skills ;;
  all)     install_desktop; install_craft ;;
  *) echo "unknown option: $what (use all|desktop|craft|skills)"; exit 1 ;;
esac

cat <<'EOF'

Desktop apps (install on your own computer, not in the cloud):
  OpenMausBot  https://github.com/milind-soni/OpenMausBot/releases/latest
  Filee        winget install KnifeLemon.Filee   (or https://github.com/KnifeLemon/Filee/releases/latest)
EOF
