"""Hands-on 4.3 — LangChain + Gemini com input do usuário (aula usava gemini-1.5-pro-exp-0801, desligado).
Obs.: nos Gemini 3.x a Google depreciou temperature/top_p/top_k; ficam de fora."""
import os
from langchain_google_genai import ChatGoogleGenerativeAI

llm = ChatGoogleGenerativeAI(model=os.environ.get("MODEL_GEMINI", "gemini-3.8-flash"),  # lê GOOGLE_API_KEY
                             max_retries=1, timeout=60)  # sem isso, um 429 do plano grátis vira minutos de retentativa silenciosa
destino = input("Qual seu próximo destino: ")
messages = [
    {"role": "system", "content": "Você é um assistente especializado em fornecer dicas de viagem, recomendações de destinos e informações sobre cultura local."},
    {"role": "user", "content": destino},
]
resp = llm.invoke(messages)
print(f"\n[modelo: {llm.model}]\n")
print(resp.text if hasattr(resp, "text") and isinstance(resp.text, str) else resp.content)
