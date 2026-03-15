import streamlit as st
import ollama
import json
import os
import time
import uuid

st.set_page_config(page_title="Python AI", layout="wide")

MEMORY_FILE = "memory.json"


# ================= LOAD MEMORY =================

if os.path.exists(MEMORY_FILE):
    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            memory = json.load(f)
    except:
        memory = {"chats": {}}
else:
    memory = {"chats": {}}


def save_memory():
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(memory, f, ensure_ascii=False, indent=2)


# ================= SESSION =================

if "chat_id" not in st.session_state:
    if memory["chats"]:
        st.session_state.chat_id = list(memory["chats"].keys())[0]
    else:
        new_id = str(uuid.uuid4())
        memory["chats"][new_id] = {"messages": []}
        st.session_state.chat_id = new_id
        save_memory()


# ================= SIDEBAR =================

st.sidebar.title("💬 Chats")

# NEW CHAT
if st.sidebar.button("➕ New Chat"):
    new_id = str(uuid.uuid4())
    memory["chats"][new_id] = {"messages": []}
    st.session_state.chat_id = new_id
    save_memory()
    st.rerun()


# LIST CHAT
for chat_id in list(memory["chats"].keys()):

    col1, col2 = st.sidebar.columns([4,1])

    with col1:
        if st.button(f"Chat {chat_id[:5]}", key=chat_id):
            st.session_state.chat_id = chat_id
            st.rerun()

    with col2:
        if st.button("🗑", key="del"+chat_id):
            del memory["chats"][chat_id]

            if st.session_state.chat_id == chat_id:
                if memory["chats"]:
                    st.session_state.chat_id = list(memory["chats"].keys())[0]
                else:
                    new_id = str(uuid.uuid4())
                    memory["chats"][new_id] = {"messages": []}
                    st.session_state.chat_id = new_id

            save_memory()
            st.rerun()


# ================= MAIN =================

st.title("🐍 Python AI")

messages = memory["chats"][st.session_state.chat_id]["messages"]


# Welcome screen
if len(messages) == 0:
    st.markdown(
        "<h2 style='text-align:center;margin-top:200px;'>Welcome back!</h2>",
        unsafe_allow_html=True
    )


# SHOW CHAT
for msg in messages:

    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


# INPUT
prompt = st.chat_input("Hỏi về Python...")

if prompt:

    messages.append({"role": "user", "content": prompt})
    save_memory()

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):

        placeholder = st.empty()
        placeholder.markdown("...")

        time.sleep(0.3)

        response = ollama.chat(
            model="qwen2:0.5b",
            messages=[{
                "role": "system",
                "content": "Bạn là chuyên gia Python. Trả lời rõ ràng, có code ví dụ."
            }] + messages
        )

        reply = response["message"]["content"]

        placeholder.markdown(reply)

    messages.append({"role": "assistant", "content": reply})
    save_memory()