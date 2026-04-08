"""In-memory session store for per-user conversation history."""

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional


@dataclass
class Message:
    role: str  # "user" | "assistant"
    content: str


@dataclass
class Session:
    session_id: str
    messages: list[Message] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def add(self, role: str, content: str) -> None:
        self.messages.append(Message(role=role, content=content))

    def to_context(self, max_messages: int = 20) -> str:
        """Format recent history as a context string for the agent."""
        recent = self.messages[-max_messages:]
        if not recent:
            return ""
        lines = ["[Conversation so far — continue naturally from where you left off:]"]
        for msg in recent:
            prefix = "User" if msg.role == "user" else "Celeste"
            lines.append(f"{prefix}: {msg.content}")
        return "\n".join(lines)


class SessionStore:
    def __init__(self) -> None:
        self._sessions: dict[str, Session] = {}

    def create(self) -> Session:
        session_id = str(uuid.uuid4())
        session = Session(session_id=session_id)
        self._sessions[session_id] = session
        return session

    def get(self, session_id: str) -> Optional[Session]:
        return self._sessions.get(session_id)

    def get_or_create(self, session_id: Optional[str]) -> Session:
        if session_id:
            session = self._sessions.get(session_id)
            if session:
                return session
        return self.create()

    def clear(self, session_id: str) -> None:
        if session_id in self._sessions:
            self._sessions[session_id].messages.clear()

    def delete(self, session_id: str) -> None:
        self._sessions.pop(session_id, None)
