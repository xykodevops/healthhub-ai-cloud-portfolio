"""Hands-on 4.4 (parte 1) — LangChain + Groq: slogans (aula usava llama3-70b-8192; os Llama de texto saíram do Groq → gpt-oss-120b)."""
import os, sys
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

chat = ChatGroq(temperature=0.7, model=os.environ.get("MODEL_GROQ", "openai/gpt-oss-120b"))
prompt = ChatPromptTemplate.from_messages([
    ("system", "Você é um redator publicitário especializado em criar slogans impactantes."),
    ("human", "Preciso de um slogan para uma empresa que faz {input}."),
])
chain = prompt | chat
negocio = " ".join(sys.argv[1:]) or "soluções de energia renovável"
print(f"[negócio: {negocio} | modelo: {chat.model_name}]\n")
print(chain.invoke({"input": negocio}).content)
