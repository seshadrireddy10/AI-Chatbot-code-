import streamlit as st
import requests
from duckduckgo_search import DDGS

st.set_page_config(
    page_title="ChatGPT Search (Ollama)",
    page_icon="🌐",
    layout="centered"
)

# ChatGPT Search dark-theme & pill-bar styling
st.markdown("""
    <style>
    .stApp {
        background-color: #212121;
        color: #ECECEC;
    }
    section[data-testid="stSidebar"] {
        background-color: #171717;
    }
    .stChatInputContainer {
        border-radius: 26px !important;
        background-color: #2F2F2F !important;
        border: 1px solid #424242 !important;
        padding: 4px 12px !important;
    }
    .source-pill {
        display: inline-block;
        background-color: #2F2F2F;
        border: 1px solid #424242;
        border-radius: 14px;
        padding: 4px 12px;
        margin: 4px 6px 4px 0;
        font-size: 0.85rem;
        color: #ECECEC !important;
        text-decoration: none;
    }
    .source-pill:hover {
        background-color: #3E3E3E;
    }
    </style>
""", unsafe_allow_html=True)

# Sidebar with New Chat button and Search toggle
with st.sidebar:
    if st.button("➕ New Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    st.divider()
    web_search_enabled = st.toggle("🌐 Search the web", value=True)
    model_name = st.text_input("Ollama Model", value="llama3.2:1b")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Centered ChatGPT Search welcome screen when empty
if not st.session_state.messages:
    st.markdown(
        "<h1 style='text-align: center; margin-top: 18vh; font-weight: 600;'>What can I help with?</h1>",
        unsafe_allow_html=True
    )

# Render chat history + sources
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            st.markdown("**Sources:**")
            pills = "".join(
                f"<a class='source-pill' href='{s['href']}' target='_blank'>🔗 {s['title'][:35]}...</a>"
                for s in msg["sources"]
            )
            st.markdown(pills, unsafe_allow_html=True)

# Function to fetch live web snippets
def search_web(query, max_results=4):
    try:
        with DDGS() as ddgs:
            return list(ddgs.text(query, max_results=max_results))
    except Exception:
        return []

# Bottom ChatGPT-style search bar with Send button
question = st.chat_input("Search the web or ask anything...")

if question and question.strip():
    # Display & store user prompt
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    # Generate response
    with st.chat_message("assistant"):
        sources = []
        prompt_to_send = question

        if web_search_enabled:
            with st.status("🌐 Searching the web...", expanded=False) as status:
                sources = search_web(question)
                if sources:
                    context = "\n\n".join(
                        f"Source [{i+1}] ({s['title']} - {s['href']}): {s['body']}"
                        for i, s in enumerate(sources)
                    )
                    prompt_to_send = (
                        f"Answer the user's question clearly using the web search results below. "
                        f"Cite sources like [1], [2] where helpful.\n\n"
                        f"Web Results:\n{context}\n\n"
                        f"Question: {question}"
                    )
                    status.update(label=f"Found {len(sources)} web sources", state="complete")
                else:
                    status.update(label="No live web results found, using local model", state="complete")

        with st.spinner("Generating answer..."):
            try:
                response = requests.post(
                    "http://localhost:11434/api/generate",
                    json={
                        "model": model_name,
                        "prompt": prompt_to_send,
                        "stream": False
                    },
                    timeout=120
                )
                response.raise_for_status()
                answer = response.json()["response"]

                st.markdown(answer)

                if sources:
                    st.markdown("**Sources:**")
                    pills = "".join(
                        f"<a class='source-pill' href='{s['href']}' target='_blank'>🔗 {s['title'][:35]}...</a>"
                        for s in sources
                    )
                    st.markdown(pills, unsafe_allow_html=True)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })
            except requests.RequestException as error:
                st.error(f"Ollama connection error: {error}")

