#!/usr/bin/env bash
# Rodar na pasta do backend. Esvazia o bucket de audios e remove os 7 servicos.
# O user-service sai por ultimo: os outros importam a API que ele cria.
set -eo pipefail
conta=$(aws sts get-caller-identity --query Account --output text)
aws s3 rm "s3://hh-dev-$conta-ai-interaction" --recursive || true
base=$PWD
for s in ai-interaction appointment doctor medical-image patient transcription user; do
  echo "=== $s"
  (cd "$base/src/services/$s-service" && npx serverless remove --stage dev </dev/null)
done
