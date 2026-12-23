"""Hands-on 4.2 — LangChain + OpenAI: assistente de viagem.
Uso: python 2_langchain_openai.py "Quais locais à noite para visitar em Belo Horizonte?"  (sem argumento: Aracaju)"""
import os, sys
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model=os.environ.get("MODEL_OPENAI", "gpt-4.1-mini"),
                 temperature=1, max_tokens=500, frequency_penalty=1, presence_penalty=1)
pergunta = " ".join(sys.argv[1:]) or "Aracaju"
messages = [
    {"role": "system", "content": "Você é um assistente especializado em fornecer dicas de viagem, recomendações de destinos e informações sobre cultura local."},
    {"role": "user", "content": pergunta},
]
print(f"[pergunta: {pergunta}]\n")
print(llm.invoke(messages).content)
