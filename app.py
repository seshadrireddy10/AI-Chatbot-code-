import streamlit as st
import requests

st.set_page_config(
    page_title="AI Chatbot",
    page_icon="🤖",
    layout="centered"
)

# Custom CSS for a sleek, ChatGPT-style rounded search bar
st.markdown("""
    <style>
    .stChatInputContainer {
        border-radius: 24px !important;
        padding: 4px 10px !important;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1) !important;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize conversation history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Show a centered ChatGPT-style welcome screen when chat is empty
if not st.session_state.messages:
    st.markdown(
        "<h2 style='text-align: center; margin-top: 15vh;'>What can I help with?</h2>",
        unsafe_allow_html=True
    )

# Display previous messages from history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# ChatGPT-style bottom search bar with built-in Send button (Enter or click)
question = st.chat_input("Message AI Chatbot...")

if question and question.strip():
    # 1. Save and display user message
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    # 2. Fetch and display AI response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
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

                st.write(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})
            except requests.RequestException as error:
                st.error(f"Ollama connection error: {error}")

