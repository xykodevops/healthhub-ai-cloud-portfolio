#!/usr/bin/env bash
# HealthHub (etapas Azure, GCP e RAG): baixa, ajusta versoes e instala. Nao faz deploy nem mexe em chaves.
set -eo pipefail
export NVM_DIR="$HOME/.nvm"; [ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"
cd ~
URL=${HH_ZIP_URL:?defina HH_ZIP_URL com o link do zip do projeto, que esta na aula}
[ -f healthhub-module-7.zip ] || wget -q "$URL"
[ -d healthhub-module-7 ] || unzip -q healthhub-module-7.zip
cd healthhub-module-7/health-hub-backend

echo "=== 0. Disco e versoes"
df -h / | tail -1
echo "node $(node -v)"

echo "=== 1. Runtime: nodejs18.x -> nodejs22.x"
sed -i 's/runtime: nodejs18\.x/runtime: nodejs22.x/' src/services/*/serverless.yml
grep -H "runtime:" src/services/*/serverless.yml

echo "=== 2. Dependencias do backend (alguns minutos)"
npm install --no-audit --no-fund --loglevel=error
for s in src/services/*; do
  echo "--- $(basename "$s")"
  (cd "$s" && npm install --no-audit --no-fund --loglevel=error --save-dev serverless@3.40.0)
done

echo "=== 3. Dependencias do frontend"
(cd ../health-hub-frontend && npm install --no-audit --no-fund --loglevel=error)

echo "=== 4. Serverless em cada servico (esperado: 3.40.0)"
for s in src/services/*; do
  echo "$(basename "$s"): $(node -p "require('./$s/node_modules/serverless/package.json').version")"
done

echo "=== 5. Pontos que faltam preencher antes do deploy"
grep -Hn "your-azure-speech\|your-openai-key\|your-assistant-id" src/services/*/serverless.yml || true
[ -f src/services/medical-image-service/google-credentials.json ] \
  && echo "google-credentials.json: presente" \
  || echo "google-credentials.json: FALTA (o deploy falha sem ele)"
echo "=== PRONTO PARA AS CHAVES (deploy so depois)"
