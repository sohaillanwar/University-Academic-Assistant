"""Advanced Streamlit frontend for the University Academic Assistant.

Frontend stage only:
- Uses the existing FastAPI GET / and POST /chat endpoints.
- Does not alter the backend, ChromaDB collection, or document ingestion.
- Does not pretend that unsupported upload/admin endpoints exist.
"""
from __future__ import annotations

# Ensure the project root is importable when Streamlit launches this file
# directly from the frontend directory.
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from frontend.api_client import get_api_client
from frontend.catalog import NAVIGATION
from frontend.state import (
    add_message,
    clear_conversation,
    conversation_as_markdown,
    conversation_as_text,
    initialize_state,
    save_prompt,
)
from frontend.theme import inject_theme
from frontend.ui_components import (
    render_chat_history,
    render_dashboard,
    render_hero,
    render_history_search,
    render_page_intro,
    render_recent_questions,
    render_sidebar,
    render_suggested_questions,
)


# ---------------------------------------------------------------------------
# Page setup
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="University Academic Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": "https://docs.streamlit.io/",
        "Report a bug": None,
        "About": "University Academic Assistant — RAG-powered academic workspace.",
    },
)

initialize_state()
inject_theme()
api = get_api_client()


# ---------------------------------------------------------------------------
# Utility functions
# ---------------------------------------------------------------------------
def set_pending_prompt(prompt: str) -> None:
    st.session_state.pending_prompt = prompt.strip()


def handle_clear_conversation() -> None:
    clear_conversation()


def submit_question(question: str) -> None:
    """Send a question, render the result, and persist both chat messages."""
    cleaned = question.strip()
    if not cleaned:
        return

    add_message("user", cleaned)
    with st.chat_message("user", avatar="🧑‍🎓"):
        st.markdown(cleaned)

    with st.chat_message("assistant", avatar="🎓"):
        with st.spinner("Searching university documents and generating an answer..."):
            result = api.ask(cleaned)

        if result.ok:
            st.markdown(result.answer)
            if result.sources and st.session_state.show_sources:
                from frontend.ui_components import render_source_list
                render_source_list(result.sources)

            st.caption(
                f"Generated in {result.elapsed_seconds:.2f}s · "
                f"HTTP {result.status_code or 'OK'}"
            )
            add_message(
                "assistant",
                result.answer,
                sources=result.sources,
                metadata={
                    "elapsed_seconds": result.elapsed_seconds,
                    "status_code": result.status_code,
                },
            )
        else:
            st.error(result.error)
            st.info(
                "Check that Ollama is running and that the FastAPI server can reach "
                "the RAG pipeline. This frontend has not changed your backend."
            )
            add_message(
                "assistant",
                f"Request error: {result.error}",
                metadata={"error": True},
            )


def render_api_status() -> bool:
    """Check the existing FastAPI root route on demand."""
    left, right = st.columns([1, 5])
    with left:
        check = st.button("↻ Check API", use_container_width=True)
    if check or st.session_state.last_api_status is None:
        ok, message, latency = api.check_connection()
        st.session_state.last_api_status = ok
        st.session_state.last_api_latency = latency
        st.session_state.api_status_message = message
    with right:
        if st.session_state.last_api_status:
            st.success(
                f"Backend connected · {st.session_state.last_api_latency:.2f}s"
            )
        else:
            st.warning(st.session_state.get(
                "api_status_message", "Backend status has not been checked."
            ))
    return bool(st.session_state.last_api_status)


def render_export_panel() -> None:
    messages = st.session_state.messages
    with st.expander("⬇️ Export conversation"):
        if not messages:
            st.caption("Ask at least one question before exporting.")
            return
        markdown_data = conversation_as_markdown(messages)
        text_data = conversation_as_text(messages)
        first, second = st.columns(2)
        with first:
            st.download_button(
                "Download Markdown",
                data=markdown_data,
                file_name="academic_assistant_conversation.md",
                mime="text/markdown",
                use_container_width=True,
            )
        with second:
            st.download_button(
                "Download TXT",
                data=text_data,
                file_name="academic_assistant_conversation.txt",
                mime="text/plain",
                use_container_width=True,
            )


def render_prompt_save_control() -> None:
    with st.expander("☆ Save a reusable prompt"):
        prompt = st.text_input(
            "Prompt to save",
            placeholder="Enter a question you want to reuse...",
            key="prompt_to_save",
        )
        if st.button("Save prompt", use_container_width=True):
            if prompt.strip():
                save_prompt(prompt)
                st.success("Prompt saved for this browser session.")
            else:
                st.warning("Enter a prompt first.")


def render_about_page() -> None:
    st.markdown("### System architecture")
    st.markdown(
        """
        <div class="panel-card">
        <strong style="color:#f1cf79">Question</strong> → Streamlit frontend →
        FastAPI <code>/chat</code> endpoint → RAG retrieval →
        ChromaDB context → local language model → answer and source names.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("### Current frontend integration")
    st.write(
        "- Sends questions to the existing `POST /chat` endpoint.\n"
        "- Checks backend availability through the existing `GET /` route.\n"
        "- Displays the answer and returned source names.\n"
        "- Keeps chat history in Streamlit session state.\n"
        "- Exports the current conversation as Markdown or plain text."
    )
    st.warning(
        "The current API response contains answer and source names. Features such as "
        "PDF upload, authentication, admin management, and database statistics require "
        "backend endpoints and are not represented as working controls here."
    )


# ---------------------------------------------------------------------------
# Sidebar and top-level navigation
# ---------------------------------------------------------------------------
api_status = render_api_status()
active_page = render_sidebar(handle_clear_conversation, api_status)
render_hero()
render_page_intro(active_page)


# ---------------------------------------------------------------------------
# Page-specific content
# ---------------------------------------------------------------------------
if active_page == "🏠 Dashboard":
    render_dashboard(st.session_state.messages)
    st.markdown("---")
    render_suggested_questions(active_page)

elif active_page == "ℹ️ About the Project":
    render_about_page()
    render_suggested_questions(active_page)

elif active_page == "🗂️ My Saved Prompts":
    render_suggested_questions(active_page)

else:
    render_suggested_questions(active_page)


# ---------------------------------------------------------------------------
# Chat workspace
# ---------------------------------------------------------------------------
st.markdown("---")
render_recent_questions(st.session_state.messages)
render_chat_history(st.session_state.messages)


# ---------------------------------------------------------------------------
# Chat input: supports typed questions and selected suggested prompts
# ---------------------------------------------------------------------------
typed_question = st.chat_input(
    "Ask a question about your indexed university documents..."
)

pending_question = st.session_state.pending_prompt
question_to_send = typed_question or pending_question

if question_to_send:
    st.session_state.pending_prompt = ""
    submit_question(question_to_send)


# ---------------------------------------------------------------------------
# History search, prompt saving, and export tools
# ---------------------------------------------------------------------------
with st.expander("🧰 Conversation tools"):
    tool_tabs = st.tabs(["Search history", "Save prompt", "Export"])
    with tool_tabs[0]:
        render_history_search(st.session_state.messages)
    with tool_tabs[1]:
        render_prompt_save_control()
    with tool_tabs[2]:
        render_export_panel()


# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="footer">
      <hr>
      <strong>UNIVERSITY ACADEMIC ASSISTANT</strong><br>
      Retrieval-Augmented Generation · Local LLM · University Knowledge Base<br>
      Frontend release 3.0 — connected to the existing FastAPI contract
    </div>
    """,
    unsafe_allow_html=True,
)
