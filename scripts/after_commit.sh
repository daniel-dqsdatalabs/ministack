#!/bin/bash

echo "Executando ./scripts/bump_version.sh..."
./scripts/bump_version.sh

echo "Executando git push --follow-tags..."
git push --follow-tags

echo "Todos os comandos foram executados."