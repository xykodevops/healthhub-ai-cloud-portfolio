#!/usr/bin/env bash
# Rodar na pasta do backend. Atualiza o runtime e fixa a versao do Serverless. Nao faz deploy.
set -eo pipefail

sed -i 's/runtime: nodejs18\.x/runtime: nodejs22.x/' src/services/*/serverless.yml

npm install
for s in src/services/*; do
  # Sem isto, o peer dependency do serverless-webpack traz o Serverless v4
  (cd "$s" && npm install --save-dev serverless@3.40.0)
done

for s in src/services/*; do
  echo "$(basename "$s"): $(node -p "require('./$s/node_modules/serverless/package.json').version")"
done
