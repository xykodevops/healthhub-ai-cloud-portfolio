"""Hands-on 4.5 (parte 2) — backend: chain LangChain + Groq que gera o slogan."""
import os
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

chat = ChatGroq(temperature=0.7, model=os.environ.get("MODEL_GROQ", "openai/gpt-oss-120b"))
prompt = ChatPromptTemplate.from_messages([
    ("system", "Você é um redator publicitário especializado em criar slogans impactantes."),
    ("human", "Preciso de um slogan para uma empresa que faz {input}."),
])
chain = prompt | chat

def get_slogan(input_text: str) -> str:
    return chain.invoke({"input": input_text}).content
