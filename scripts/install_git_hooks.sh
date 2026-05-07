#!/usr/bin/env bash
# Instala os git hooks locais usados pelo projeto.
#
# - commit-msg : valida que a mensagem segue Conventional Commits (commitizen).
# - post-commit: avisa quando há commits acumulados desde a última tag e
#                sugere rodar ./scripts/bump_version.sh (não bumpa automaticamente
#                para evitar poluir o histórico e causar loops de hook).

set -euo pipefail

cd "$(dirname "$0")/.."

HOOKS_DIR="$(git rev-parse --git-path hooks)"
mkdir -p "$HOOKS_DIR"

cat > "$HOOKS_DIR/commit-msg" <<'HOOK'
#!/usr/bin/env bash
# Valida a mensagem do commit usando commitizen (Conventional Commits).
set -e
uv run cz check --commit-msg-file "$1"
HOOK
chmod +x "$HOOKS_DIR/commit-msg"

cat > "$HOOKS_DIR/post-commit" <<'HOOK'
#!/usr/bin/env bash
# Sugere bump de versão quando há commits relevantes desde a última tag.
set -e

last_tag="$(git describe --tags --abbrev=0 2>/dev/null || true)"
if [[ -z "$last_tag" ]]; then
    range="HEAD"
else
    range="${last_tag}..HEAD"
fi

count="$(git log --oneline "$range" 2>/dev/null | wc -l | tr -d ' ')"
if [[ "$count" -gt 0 ]]; then
    echo "[hint] $count commit(s) desde ${last_tag:-o início}. Rode ./scripts/bump_version.sh para liberar uma nova versão."
fi
HOOK
chmod +x "$HOOKS_DIR/post-commit"

echo "[ok] Hooks instalados em $HOOKS_DIR"
echo "     - commit-msg  (valida Conventional Commits)"
echo "     - post-commit (sugere bump de versão)"
