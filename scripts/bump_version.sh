#!/usr/bin/env bash
# Bump da versão do projeto a partir dos commits desde a última tag.
#
# - Lê os commits no formato Conventional Commits desde a última tag.
# - Decide automaticamente se o bump é MAJOR / MINOR / PATCH.
# - Atualiza pyproject.toml, gera/atualiza CHANGELOG.md e cria a tag git.
#
# Uso:
#   ./scripts/bump_version.sh                # bump automático (recomendado)
#   ./scripts/bump_version.sh --dry-run      # mostra o que seria feito
#   ./scripts/bump_version.sh --increment MAJOR|MINOR|PATCH

set -euo pipefail

cd "$(dirname "$0")/.."

if ! command -v uv >/dev/null 2>&1; then
    echo "[erro] 'uv' não encontrado no PATH" >&2
    exit 1
fi

if [[ -n "$(git status --porcelain)" ]]; then
    echo "[erro] Working tree não está limpo. Commit ou stash antes de bumpar." >&2
    exit 1
fi

echo "[info] Rodando 'cz bump' $*"
uv run cz bump --yes "$@"

echo
echo "[ok] Versão bumpada. Para publicar a tag:"
echo "     git push --follow-tags"
