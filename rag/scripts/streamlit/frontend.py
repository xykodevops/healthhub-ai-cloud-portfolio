"""Hands-on 4.5 (parte 2) — frontend Streamlit do gerador de slogans."""
import streamlit as st
from backend import get_slogan

st.title("Gerador de Slogans Impactantes")
input_text = st.text_input("Digite o tipo de serviço ou produto:")
if st.button("Gerar Slogan"):
    if input_text:
        with st.spinner("Gerando..."):
            st.success(f"Slogan Gerado: {get_slogan(input_text)}")
    else:
        st.warning("Por favor, insira um tipo de serviço ou produto.")
