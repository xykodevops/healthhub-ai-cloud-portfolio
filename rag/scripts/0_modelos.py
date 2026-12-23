"""Confere as 3 chaves e se os modelos escolhidos existem em cada provedor."""
import os
from openai import OpenAI

checks = {
    "OpenAI": (os.environ["OPENAI_API_KEY"], None, os.environ["MODEL_OPENAI"]),
    "Gemini": (os.environ["GOOGLE_API_KEY"], "https://generativelanguage.googleapis.com/v1beta/openai/", os.environ["MODEL_GEMINI"]),
    "Groq":   (os.environ["GROQ_API_KEY"], "https://api.groq.com/openai/v1", os.environ["MODEL_GROQ"]),
}
for nome, (key, base, modelo) in checks.items():
    try:
        ids = sorted(m.id.removeprefix("models/") for m in OpenAI(api_key=key, base_url=base).models.list())
        ok = "OK" if modelo in ids else "NÃO ENCONTRADO"
        print(f"{nome:7} chave OK | {modelo}: {ok}")
        if ok != "OK":
            print("        parecidos:", [i for i in ids if modelo.split('-')[0] in i][:10])
    except Exception as e:
        print(f"{nome:7} ERRO: {type(e).__name__}: {str(e)[:150]}")
