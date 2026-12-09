import json
import os
import requests
import streamlit as st

OLLAMA = os.getenv("OLLAMA_URL", "http://ollama:11434")
MODEL = os.getenv("MODEL", "llama3.2:1b")
SYSTEM_PROMPT = os.getenv("SYSTEM_PROMPT", "")


def stream_answer(messages):
    with requests.post(
        f"{OLLAMA}/api/chat",
        json={
            "model": MODEL,
            "messages": messages,
            "stream": True,
            "options": {"num_predict": 150},
        },
        stream=True,
        timeout=300,
    ) as r:
        for line in r.iter_lines():
            if not line:
                continue
            data = json.loads(line)
            if "message" in data:
                yield data["message"]["content"]
            elif "error" in data:
                yield (
                    f"Erreur Ollama : {data['error']}. "
                    f"Lancez : docker compose exec ollama ollama pull {MODEL}"
                )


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

    with st.chat_message("assistant"):
        try:
            answer = st.write_stream(stream_answer(messages))
        except requests.exceptions.ConnectionError:
            answer = "Impossible de joindre Ollama. Lancez : docker compose start ollama"
            st.write(answer)
        except requests.exceptions.Timeout:
            answer = "Ollama met trop de temps à répondre. Réessayez dans un instant."
            st.write(answer)

    st.session_state.msgs.append({"role": "assistant", "content": answer})