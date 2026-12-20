#!/usr/bin/env bash
# Rodar na pasta do backend, com o bucket de audios ja vazio.
# O user-service sai por ultimo: os outros importam a API que ele cria.
set -eo pipefail
base=$PWD
for s in ai-interaction appointment doctor patient user; do
  cd "$base/src/services/$s-service"
  npx serverless remove --stage dev </dev/null
done
