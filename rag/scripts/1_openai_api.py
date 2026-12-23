"""Hands-on 4.1 — OpenAI API: ideias de posts para o LinkedIn (aula usava gpt-3.5-turbo)."""
import os
from openai import OpenAI

client = OpenAI()  # lê OPENAI_API_KEY do ambiente
model = os.environ.get("MODEL_OPENAI", "gpt-4.1-mini")

response = client.chat.completions.create(
    model=model,
    frequency_penalty=1,
    presence_penalty=1,
    temperature=1,
    max_tokens=500,
    n=1,
    messages=[
        {"role": "system", "content": "Você é um assistente IA que sempre responde em Português do Brasil"},
        {"role": "user", "content": "Sugira 3 ideias de posts no LinkedIn voltados para iniciantes sobre Inteligência Artificial."},
    ],
)
print(f"[modelo: {response.model} | tokens: {response.usage.total_tokens}]\n")
print(response.choices[0].message.content)
