# Uso: source scripts/chaves.sh
# Carrega as chaves de ~/.tcb-keys em variáveis de ambiente (sem imprimir).
for par in OPENAI_API_KEY:openai GOOGLE_API_KEY:gemini GROQ_API_KEY:groq; do
  v=${par%%:*}; f=~/.tcb-keys/${par#*:}.txt
  if [ -s "$f" ]; then export "$v=$(tr -d '\r\n ' < "$f")"; echo "$v ok"; else echo "$v FALTANDO ($f)"; fi
done
# Modelos atuais (os da aula foram descontinuados); troque aqui se algum sair do ar.
export MODEL_OPENAI=${MODEL_OPENAI:-gpt-4.1-mini}
export MODEL_GEMINI=${MODEL_GEMINI:-gemini-3.1-flash-lite}
export MODEL_GROQ=${MODEL_GROQ:-openai/gpt-oss-120b}
