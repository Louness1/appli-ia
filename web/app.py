import os
import requests
import streamlit as st

OLLAMA = os.getenv("OLLAMA_URL", "http://ollama:11434")
MODEL = os.getenv("MODEL", "llama3.2:1b")
SYSTEM_PROMPT = os.getenv("SYSTEM_PROMPT", "")

st.title("Mon assistant IA")

if "msgs" not in st.session_state:
    st.session_state.msgs = []

for m in st.session_state.msgs:
    st.chat_message(m["role"]).write(m["content"])

if prompt := st.chat_input("Posez votre question"):
    st.session_state.msgs.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)

    messages = st.session_state.msgs
    if SYSTEM_PROMPT:
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + messages

    with st.spinner("Réflexion..."):
        try:
            r = requests.post(
                f"{OLLAMA}/api/chat",
                json={"model": MODEL, "messages": messages, "stream": False},
                timeout=300,
            )
            data = r.json()
            if "message" in data:
                answer = data["message"]["content"]
            else:
                answer = (
                    f"Erreur Ollama : {data.get('error', 'réponse inattendue')}. "
                    f"Lancez : docker compose exec ollama ollama pull {MODEL}"
                )
        except requests.exceptions.ConnectionError:
            answer = "Impossible de joindre Ollama. Lancez : docker compose start ollama"
        except requests.exceptions.Timeout:
            answer = "Ollama met trop de temps à répondre. Réessayez dans un instant."

    st.session_state.msgs.append({"role": "assistant", "content": answer})
    st.chat_message("assistant").write(answer)