#!/usr/bin/env bash
# HealthHub (Azure + GCP + RAG): coloca as chaves (de ~/keys) nos lugares certos e faz o ajuste do RAG.
# Nao imprime nenhuma chave. Rodar na estacao de trabalho (EC2), depois do preparar-backend.sh.
set -euo pipefail
S=~/healthhub-module-7/health-hub-backend/src/services
K=~/keys
for f in openai.txt azure-speech.txt tcb-hh-sa.json; do [ -s "$K/$f" ] || { echo "FALTA $K/$f"; exit 1; }; done

echo "=== 1. GCP: google-credentials.json (medical-image-service)"
install -m 600 "$K/tcb-hh-sa.json" "$S/medical-image-service/google-credentials.json"
node -e 'const c=require(process.argv[1]); console.log("project_id:", c.project_id, "| client_email:", c.client_email)' "$S/medical-image-service/google-credentials.json"

echo "=== 2. Azure: chave e regiao do Speech (transcription-service)"
AZ=$(tr -d '\r\n ' < "$K/azure-speech.txt") perl -pi -e 's/your-azure-speech-key/$ENV{AZ}/; s/your-azure-speech-region/centralus/' "$S/transcription-service/serverless.yml"

echo "=== 3. RAG: chave OpenAI; remove ASSISTANT_ID e runThread() (Assistants API descontinuada)"
OK=$(tr -d '\r\n ' < "$K/openai.txt") perl -pi -e 's/your-openai-key/$ENV{OK}/' "$S/ai-interaction-service/serverless.yml"
sed -i '/ASSISTANT_ID:/d' "$S/ai-interaction-service/serverless.yml"
sed -i '/^async function runThread/,$d' "$S/ai-interaction-service/src/services/aiInteractionService.ts"

echo "=== 4. Modelo OpenAI do Virtual Assistant (gpt-4o-mini se ainda existir; senao gpt-4.1-mini)"
if curl -s -H "Authorization: Bearer $(tr -d '\r\n ' < "$K/openai.txt")" https://api.openai.com/v1/models/gpt-4o-mini | grep -q '"id": *"gpt-4o-mini"'; then
  echo "gpt-4o-mini disponivel: mantido"
else
  sed -i 's/model: "gpt-4o-mini"/model: "gpt-4.1-mini"/g' "$S/ai-interaction-service/src/services/aiInteractionService.ts"
  echo "gpt-4o-mini indisponivel: trocado por gpt-4.1-mini"
fi
grep -n 'model: "' "$S/ai-interaction-service/src/services/aiInteractionService.ts"

echo "=== 5. Conferencia (esperado: nada de placeholder, nada de runThread/ASSISTANT_ID)"
grep -rn "your-openai-key\|your-azure-speech\|your-assistant-id\|ASSISTANT_ID\|runThread" "$S"/*/serverless.yml "$S"/ai-interaction-service/src || echo "OK: nenhum placeholder nem runThread"
grep -n "OPEN_AI_KEY\|AZURE_SPEECH" "$S"/*/serverless.yml | sed -E 's/(: ").+(")/\1(definida)\2/'
echo "=== PRONTO PARA O DEPLOY"
