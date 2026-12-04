"""Reusable Streamlit presentation components."""
from __future__ import annotations

from typing import Any, Callable

import streamlit as st

from frontend.catalog import FAQ_ITEMS, NAVIGATION, QUICK_ACTIONS
from frontend.state import (
    conversation_stats,
    filter_messages,
    get_recent_questions,
)


def render_brand() -> None:
    st.markdown(
        """
        <div class="brand-mark">
          <div class="brand-icon">🎓</div>
          <div>
            <div class="brand-title">UNIVERSITY AI</div>
            <div class="brand-subtitle">Academic knowledge workspace</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar(
    on_clear: Callable[[], None],
    api_status: bool | None = None,
) -> str:
    """Render grouped navigation and user controls."""
    with st.sidebar:
        render_brand()
        st.caption("Navigate your academic workspace")
        st.markdown("---")
        st.markdown("#### 🧭 MAIN MENU")

        groups = {}
        for label, item in NAVIGATION.items():
            groups.setdefault(item["group"], []).append(label)

        selected = st.session_state.get("active_page", "🏠 Dashboard")
        for group_name, labels in groups.items():
            st.caption(group_name.upper())
            for label in labels:
                is_selected = selected == label
                button_label = f"{'● ' if is_selected else ''}{label}"
                if st.button(
                    button_label,
                    key=f"nav_{label}",
                    use_container_width=True,
                    type="primary" if is_selected else "secondary",
                ):
                    selected = label
                    st.session_state.active_page = label
                    st.rerun()

        st.markdown("---")
        st.markdown("#### ⚙️ WORKSPACE SETTINGS")
        st.session_state.show_sources = st.toggle(
            "Show retrieved references",
            value=st.session_state.show_sources,
        )
        st.session_state.answer_style = st.selectbox(
            "Preferred answer format",
            ["Detailed", "Concise", "Exam-style"],
            index=["Detailed", "Concise", "Exam-style"].index(
                st.session_state.answer_style
            ),
            help="This is a frontend preference only. The current backend does not receive this setting.",
        )
        st.session_state.compact_mode = st.toggle(
            "Compact chat display",
            value=st.session_state.compact_mode,
        )

        st.markdown("---")
        if api_status is True:
            st.markdown('<span class="status-pill status-good">● API CONNECTED</span>', unsafe_allow_html=True)
        elif api_status is False:
            st.markdown('<span class="status-pill status-bad">● API OFFLINE</span>', unsafe_allow_html=True)
        else:
            st.markdown('<span class="status-pill status-warn">● NOT CHECKED</span>', unsafe_allow_html=True)

        if st.button("＋ New conversation", use_container_width=True):
            on_clear()
            st.rerun()
        if st.button("🗑 Clear conversation", use_container_width=True):
            on_clear()
            st.rerun()

        st.caption("RAG • FastAPI • ChromaDB • Local LLM")
    return selected


def render_hero() -> None:
    st.markdown(
        """
        <div class="hero">
          <div class="hero-icon">🎓</div>
          <div class="eyebrow">Your digital academic workspace</div>
          <h1>UNIVERSITY ACADEMIC ASSISTANT</h1>
          <p>Ask questions. Explore university documents. Learn with context.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_page_intro(page: str) -> None:
    item = NAVIGATION[page]
    st.markdown(
        f"""
        <div class="section-intro">
          <div class="section-intro-title">{page}</div>
          <div class="section-intro-copy">{item['description']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_dashboard(messages: list[dict[str, Any]]) -> None:
    stats = conversation_stats(messages)
    st.markdown("### Workspace overview")
    columns = st.columns(4)
    metrics = [
        ("Questions asked", stats["questions"], "In this session"),
        ("Answers received", stats["answers"], "Assistant responses"),
        ("References shown", stats["references"], "Retrieved source entries"),
        ("Conversation ID", st.session_state.conversation_id, "Local session"),
    ]
    for column, (label, value, note) in zip(columns, metrics):
        with column:
            st.markdown(
                f"""
                <div class="metric-card">
                  <div class="metric-label">{label}</div>
                  <div class="metric-value">{value}</div>
                  <div class="metric-note">{note}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("### Quick access")
    cols = st.columns(4)
    for col, (icon, title, prompt) in zip(cols, QUICK_ACTIONS):
        with col:
            st.markdown(
                f"""
                <div class="feature-card">
                  <div class="feature-icon">{icon}</div>
                  <div class="feature-title">{title}</div>
                  <div class="feature-copy">Open this learning workflow with one click.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(f"Open {title}", key=f"quick_{title}", use_container_width=True):
                st.session_state.pending_prompt = prompt
                st.session_state.active_page = "💬 Academic Assistant"
                st.rerun()

    st.markdown("### Frequently asked questions")
    for question, answer in FAQ_ITEMS:
        with st.expander(question):
            st.write(answer)


def render_suggested_questions(page: str) -> None:
    """Render question cards with stable keys."""
    st.markdown("### ✨ Suggested questions")
    st.markdown(
        '<div class="prompt-hint">Choose a prompt to send it to your academic assistant.</div>',
        unsafe_allow_html=True,
    )
    questions = NAVIGATION[page]["questions"]
    if page == "🗂️ My Saved Prompts":
        questions = st.session_state.saved_prompts
        if not questions:
            st.info("You have not saved any prompts in this session yet.")
            return

    if not questions:
        return

    columns_per_row = 2
    for row_start in range(0, len(questions), columns_per_row):
        columns = st.columns(columns_per_row)
        for offset, column in enumerate(columns):
            index = row_start + offset
            if index >= len(questions):
                continue
            prompt = questions[index]
            with column:
                if st.button(
                    prompt,
                    key=f"suggest_{page}_{index}",
                    use_container_width=True,
                ):
                    st.session_state.pending_prompt = prompt
                    st.rerun()
                if page == "🗂️ My Saved Prompts":
                    if st.button(
                        "Remove saved prompt",
                        key=f"remove_saved_{index}",
                        use_container_width=True,
                    ):
                        st.session_state.saved_prompts.remove(prompt)
                        st.rerun()


def render_recent_questions(messages: list[dict[str, Any]]) -> None:
    recent = get_recent_questions(messages)
    if not recent:
        return
    with st.expander("🕘 Recent questions"):
        for index, question in enumerate(recent):
            if st.button(
                question,
                key=f"recent_question_{index}",
                use_container_width=True,
            ):
                st.session_state.pending_prompt = question
                st.rerun()


def render_source_list(sources: list[str]) -> None:
    if not sources:
        return
    with st.expander("📚 Retrieved reference documents"):
        st.markdown(
            """
            <div class="source-note">
            These are documents returned by retrieval as context candidates.
            Their presence does not guarantee that they contain the exact answer.
            Verify important information in the original document.
            </div>
            """,
            unsafe_allow_html=True,
        )
        for index, source in enumerate(sources, start=1):
            st.caption(f"{index}. 📄 {source}")


def render_chat_history(messages: list[dict[str, Any]]) -> None:
    st.markdown("### 💬 Conversation")
    if not messages:
        st.info("Your conversation will appear here. Start with a suggested question or type below.")
        return

    for message in messages:
        role = message.get("role", "assistant")
        avatar = "🧑‍🎓" if role == "user" else "🎓"
        with st.chat_message(role, avatar=avatar):
            st.markdown(message.get("content", ""))
            if (
                role == "assistant"
                and message.get("sources")
                and st.session_state.show_sources
            ):
                render_source_list(message["sources"])
            metadata = message.get("metadata") or {}
            if role == "assistant" and metadata.get("elapsed_seconds") is not None:
                st.caption(f"Response time: {metadata['elapsed_seconds']:.2f}s")


def render_history_search(messages: list[dict[str, Any]]) -> None:
    st.markdown("### 🔎 Search this conversation")
    search = st.text_input(
        "Search messages or source names",
        key="history_search",
        placeholder="Type a word or phrase...",
        label_visibility="collapsed",
    )
    if search.strip():
        matches = filter_messages(messages, search)
        st.caption(f"{len(matches)} matching message(s)")
        for message in matches:
            with st.container(border=True):
                st.caption(str(message.get("role", "unknown")).upper())
                st.write(message.get("content", ""))
