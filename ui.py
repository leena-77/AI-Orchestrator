"""Look and feel: CSS loading and the HTML pieces (contacts list, chat header, turns)."""
import html
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from config import ALL_MODELS


def load_css():
    css = (Path(__file__).parent / "styles.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def avatar(name, provider):
    return f'<div class="avatar {provider}">{html.escape(name[:1].upper())}</div>'


def badge(name):
    base = name.split(" ")[0]
    provider = ALL_MODELS.get(base, {}).get("provider", "gemini")
    return f'<span class="badge {provider}">{html.escape(name)}</span>'


def models_html(registry):
    """Left pane: the active models, like a contacts list."""
    rows = []
    for key, m in registry.models.items():
        is_planner = key == registry.planner
        css_class = "contact planner" if is_planner else "contact"
        tag = '<span class="tag">planner</span>' if is_planner else ""
        model_name = m.get("name", m["id"])
        rows.append(
            f'<div class="{css_class}">{avatar(key, m["provider"])}'
            f'<div class="c-text">'
            f'<div class="c-name">{html.escape(key)}{tag}</div>'
            f'<div class="c-model">{html.escape(model_name)}</div>'
            f'<div class="c-sub">{html.escape(m["role"])}</div>'
            f'</div>'
            f'<span class="dot"></span></div>'
        )
    return '<div class="pane-title">Models</div>' + "".join(rows)


def recent_html(turns):
    """Left pane: last few tasks, like a message preview list."""
    if not turns:
        return ""
    rows = []
    for t in reversed(turns[-5:]):
        used = ", ".join(sorted({r["model"].split(" ")[0] for r in t["results"]}))
        title = html.escape(t["user"][:42])
        sub = html.escape(f'{len(t["results"])} tasks: {used}')
        rows.append(f'<div class="recent"><div class="c-name">{title}</div><div class="c-sub">{sub}</div></div>')
    return '<div class="section-label">Recent</div>' + "".join(rows)


def chat_header_html(registry):
    sub = f"Planner: {registry.planner}  |  {len(registry.models)} models active"
    return (
        '<div class="chat-head"><div class="avatar">AI</div>'
        f'<div><div class="chat-title">Orchestrator</div><div class="chat-sub">{html.escape(sub)}</div></div></div>'
    )


def empty_html():
    return (
        '<div class="empty"><b>What should we work on?</b>'
        "One model plans, specialist models execute. Type a task below.</div>"
    )


def render_response_content(tasks, results):
    if len(tasks) > 1:
        st.markdown('<div class="label">Plan</div>', unsafe_allow_html=True)
        cards = "".join(
            f'<div class="task">{badge(t["model"])}<span>{html.escape(t["instruction"])}</span></div>'
            for t in tasks
        )
        st.markdown(cards, unsafe_allow_html=True)
    for i, r in enumerate(results):
        if len(tasks) > 1 or i > 0:
            st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        st.markdown(
            f'{badge(r["model"])}<span class="secs">{r["secs"]}s</span>',
            unsafe_allow_html=True,
        )
        st.markdown(r["output"])


def render_turn(turn):
    with st.chat_message("user"):
        st.markdown(f'<div class="msg-user">{html.escape(turn["user"])}</div>', unsafe_allow_html=True)
    with st.chat_message("assistant"):
        st.markdown('<div class="msg-assistant"></div>', unsafe_allow_html=True)
        render_response_content(turn["tasks"], turn["results"])


def scroll_chat():
    """Auto-scroll the chat pane smoothly to the latest response."""
    components.html(
        """
        <script>
            (function() {
                function scrollDown() {
                    try {
                        const doc = window.parent.document;
                        const c = doc.querySelector('div[data-testid="column"]:nth-child(2)') || 
                                  doc.querySelector('div[data-testid="stColumn"]:nth-child(2)');
                        if (c) {
                            c.scrollTo({ top: c.scrollHeight, behavior: 'smooth' });
                        }
                    } catch (e) {}
                }
                scrollDown();
                setTimeout(scrollDown, 60);
                setTimeout(scrollDown, 200);
                setTimeout(scrollDown, 500);
            })();
        </script>
        """,
        height=0,
        width=0,
    )