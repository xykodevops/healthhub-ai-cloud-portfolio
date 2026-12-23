"""Hands-on 4.5 (parte 1) — primeiro app Streamlit (exemplo da aula + sidebar)."""
import streamlit as st

st.title("My First Streamlit App")
name = st.text_input("Enter your name:")
st.write(f"Hello, {name}! 👋" if name else "Please enter your name above.")
age = st.slider("How old are you?", 0, 130, 25)
st.write(f"You are {age} years old.")
color = st.selectbox("What is your favorite color?", ("Blue", "Red", "Green", "Yellow", "Other"))
st.write(f"Your favorite color is {color}.")
st.sidebar.text_input("Informe o numero do pedido:")
st.sidebar.text_area("Informe o texto para sumarização:")
