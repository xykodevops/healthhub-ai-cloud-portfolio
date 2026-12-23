"""Hands-on 4.4 (parte 2) — LangChain + Groq: itinerário de 3 dias com base no destino informado."""
import os
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

chat = ChatGroq(temperature=0.7, model=os.environ.get("MODEL_GROQ", "openai/gpt-oss-120b"))
prompt = ChatPromptTemplate.from_messages([
    ("system", "Você é um especialista em viagens e vai criar um itinerário de 3 dias para o destino escolhido."),
    ("human", "Crie um itinerário detalhado para uma viagem de 3 dias em '{destino}'"),
])
chain = prompt | chat

def planejar_viagem(destino):
    r = chain.invoke({"destino": destino.strip()})
    print(f"Destino escolhido: {destino}\nItinerário de 3 dias:\n{r.content}\n" + "-" * 50)

planejar_viagem(input("Informe o destino da sua viagem: "))
