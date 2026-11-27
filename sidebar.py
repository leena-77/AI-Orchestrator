"""Left-pane controls: API key inputs (collapsed when keys.env is filled) and helper buttons."""
import os

import streamlit as st

ENV_NAMES = {
    "mistral": "MISTRAL_API_KEY",
    "openrouter": "OPENROUTER_API_KEY",
    "gemini": "GEMINI_API_KEY",
}


def get_env_or_secret(var_name: str) -> str:
    try:
        if var_name in st.secrets:
            return str(st.secrets[var_name]).strip()
    except Exception:
        pass
    return (os.getenv(var_name, "") or "").strip()


def key_inputs():
    defaults = {k: get_env_or_secret(v) for k, v in ENV_NAMES.items()}
    if any(defaults.values()):
        return defaults
    with st.expander("API keys", expanded=True):
        return {
            "mistral": st.text_input("Mistral key", type="password", value=defaults["mistral"]).strip(),
            "openrouter": st.text_input("OpenRouter key (optional)", type="password", value=defaults["openrouter"]).strip(),
            "gemini": st.text_input("Gemini key (optional)", type="password", value=defaults["gemini"]).strip(),
        }


def tools_panel(registry):
    c = registry.clients
    if "gemini" in c and st.button("List Gemini models", use_container_width=True):
        try:
            st.write([m.name for m in c["gemini"].models.list() if "flash" in m.name])
        except Exception as e:
            st.error(str(e))
    if "openrouter" in c and st.button("List OpenRouter free models", use_container_width=True):
        try:
            ids = [m.id for m in c["openrouter"].models.list().data if m.id.endswith(":free")]
            st.write(sorted(ids))
        except Exception as e:
            st.error(str(e))
    if "mistral" in c and st.button("List Mistral models", use_container_width=True):
        try:
            st.write(sorted(m.id for m in c["mistral"].models.list().data))
        except Exception as e:
            st.error(str(e))
    if st.button("Clear chat", use_container_width=True):
        st.session_state.turns = []
        st.rerun()