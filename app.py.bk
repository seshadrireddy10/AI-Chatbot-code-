import streamlit as st
import requests

st.set_page_config(
    page_title="AI Chatbot",
    page_icon="🤖"
)

st.title("My First AI Chatbot")

question = st.text_input("Ask AI anything")

if st.button("Ask"):
    if question.strip():
        with st.spinner("AI is thinking..."):
            try:
                response = requests.post(
                    "http://localhost:11434/api/generate",
                    json={
                        "model": "llama3.2:1b",
                        "prompt": question,
                        "stream": False
                    },
                    timeout=120
                )
                response.raise_for_status()
                answer = response.json()["response"]

                st.success("AI Response")
                st.write(answer)
            except requests.RequestException as error:
                st.error(f"Ollama connection error: {error}")
    else:
        st.warning("Please enter a question.")

