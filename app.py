"""Entry point: streamlit run app.py   (only wires the modules together)"""
import html
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / "keys.env")  # keys live here, not in the code

st.set_page_config(
    page_title="AI Orchestrator",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from orchestrator import run
from providers import Registry
from sidebar import key_inputs, tools_panel
from ui import chat_header_html, empty_html, load_css, models_html, render_response_content, render_turn, scroll_chat

load_css()
if "turns" not in st.session_state:
    st.session_state.turns = []

# Layout: left pane (models, keys, tools) | right pane (chat pane with aligned input bar)
left, right = st.columns([1, 2.6])

with left:
    models_slot = st.container()
    keys = key_inputs()
    tools_slot = st.container()

registry = Registry(keys)

if not registry.ready:
    with right:
        st.info("Add at least one API key (left panel, or in keys.env) to start.")
    st.stop()

with models_slot:
    st.markdown(models_html(registry), unsafe_allow_html=True)

user_input = st.chat_input("Enter your task...")

with right:
    st.markdown(chat_header_html(registry), unsafe_allow_html=True)
    if not st.session_state.turns and not user_input:
        st.markdown(empty_html(), unsafe_allow_html=True)
    for turn in st.session_state.turns:
        render_turn(turn)
    if st.session_state.turns and not user_input:
        scroll_chat()

    if user_input:
        with st.chat_message("user"):
            st.markdown(f'<div class="msg-user">{html.escape(user_input)}</div>', unsafe_allow_html=True)
        scroll_chat()
        with st.chat_message("assistant"):
            st.markdown('<div class="msg-assistant"></div>', unsafe_allow_html=True)
            try:
                with st.spinner("Orchestrating across models..."):
                    tasks, results = run(registry, user_input, warn=st.warning)
                render_response_content(tasks, results)
                st.session_state.turns.append({"user": user_input, "tasks": tasks, "results": results})
                scroll_chat()
            except Exception as e:
                st.error(f"Something went wrong: {e}")