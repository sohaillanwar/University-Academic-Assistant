"""Session-state initialization and chat-history helpers."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
import uuid

import streamlit as st


STATE_DEFAULTS: dict[str, Any] = {
    "messages": [],
    "active_page": "🏠 Dashboard",
    "pending_prompt": "",
    "conversation_id": "",
    "sidebar_expanded": True,
    "show_sources": True,
    "compact_mode": False,
    "answer_style": "Detailed",
    "history_search": "",
    "toast_message": "",
    "last_api_status": None,
    "last_api_latency": None,
    "message_feedback": {},
    "saved_prompts": [],
}


def initialize_state() -> None:
    """Create missing session keys without overwriting existing values."""
    for key, value in STATE_DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = value.copy() if isinstance(value, (list, dict)) else value
    if not st.session_state.conversation_id:
        st.session_state.conversation_id = new_conversation_id()


def new_conversation_id() -> str:
    return uuid.uuid4().hex[:12]


def create_message(
    role: str,
    content: str,
    sources: list[str] | None = None,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a stable chat record for display and export."""
    return {
        "id": uuid.uuid4().hex,
        "role": role,
        "content": content,
        "sources": sources or [],
        "metadata": metadata or {},
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


def add_message(
    role: str,
    content: str,
    sources: list[str] | None = None,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    message = create_message(role, content, sources, metadata)
    st.session_state.messages.append(message)
    return message


def clear_conversation() -> None:
    st.session_state.messages = []
    st.session_state.pending_prompt = ""
    st.session_state.conversation_id = new_conversation_id()
    st.session_state.message_feedback = {}


def conversation_stats(messages: list[dict[str, Any]]) -> dict[str, int]:
    user_count = sum(item.get("role") == "user" for item in messages)
    assistant_count = sum(item.get("role") == "assistant" for item in messages)
    source_count = sum(len(item.get("sources", [])) for item in messages)
    return {
        "messages": len(messages),
        "questions": user_count,
        "answers": assistant_count,
        "references": source_count,
    }


def filter_messages(
    messages: list[dict[str, Any]],
    search_term: str,
) -> list[dict[str, Any]]:
    needle = search_term.strip().casefold()
    if not needle:
        return messages
    return [
        message
        for message in messages
        if needle in str(message.get("content", "")).casefold()
        or any(needle in str(source).casefold() for source in message.get("sources", []))
    ]


def conversation_as_markdown(messages: list[dict[str, Any]]) -> str:
    """Export chat history as a readable Markdown transcript."""
    lines = [
        "# University Academic Assistant — Conversation",
        "",
        f"Conversation ID: `{st.session_state.get('conversation_id', 'unknown')}`",
        "",
    ]
    for message in messages:
        role = str(message.get("role", "unknown")).title()
        lines.extend([f"## {role}", "", str(message.get("content", "")), ""])
        sources = message.get("sources") or []
        if sources:
            lines.append("**Retrieved reference documents:**")
            lines.extend(f"- {source}" for source in sources)
            lines.append("")
    return "\n".join(lines)


def conversation_as_text(messages: list[dict[str, Any]]) -> str:
    """Export a plain-text transcript."""
    sections: list[str] = []
    for message in messages:
        role = str(message.get("role", "unknown")).upper()
        sections.append(f"{role}\n{message.get('content', '')}")
        sources = message.get("sources") or []
        if sources:
            sections.append("REFERENCES\n" + "\n".join(f"- {s}" for s in sources))
    return "\n\n".join(sections)


def get_recent_questions(messages: list[dict[str, Any]], limit: int = 8) -> list[str]:
    """Return recent unique user questions, newest first."""
    seen: set[str] = set()
    result: list[str] = []
    for message in reversed(messages):
        if message.get("role") != "user":
            continue
        question = str(message.get("content", "")).strip()
        key = question.casefold()
        if question and key not in seen:
            seen.add(key)
            result.append(question)
        if len(result) >= limit:
            break
    return result


def save_prompt(prompt: str) -> None:
    cleaned = prompt.strip()
    if cleaned and cleaned not in st.session_state.saved_prompts:
        st.session_state.saved_prompts.insert(0, cleaned)
        st.session_state.saved_prompts = st.session_state.saved_prompts[:30]


def remove_saved_prompt(prompt: str) -> None:
    st.session_state.saved_prompts = [
        item for item in st.session_state.saved_prompts if item != prompt
    ]
