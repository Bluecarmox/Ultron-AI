"""
============================================================
ULTRON MEMORY CORE
============================================================

Persistent long-term memory for Ultron.

Stored locally in:

    memory/memories.json

Ultron can remember:

    - facts about the user
    - important topics
    - notable events
    - autonomous thoughts
    - session history

The memory system is deliberately local.

Nothing is sent anywhere by this module itself.
"""

from __future__ import annotations

import json
from pathlib import Path
from datetime import datetime
from typing import Any


# ============================================================
# MEMORY LOCATION
# ============================================================

MEMORY_FILE = (
    Path(__file__).resolve().parent.parent
    / "memory"
    / "memories.json"
)


# ============================================================
# MEMORY LIMITS
# ============================================================

MAX_FACTS = 50
MAX_TOPICS = 50
MAX_EVENTS = 100
MAX_AUTONOMOUS_THOUGHTS = 75
MAX_SESSION_HISTORY = 50


# ============================================================
# DEFAULT MEMORY
# ============================================================

DEFAULT_MEMORY = {
    "session_count": 0,

    "user_facts": [],

    "important_topics": [],

    "events": [],

    "autonomous_thoughts": [],

    "session_history": []
}


# ============================================================
# INTERNAL HELPERS
# ============================================================

def _fresh_default_memory() -> dict:
    """
    Return a completely new memory structure.

    A new dictionary is created every time so that lists are
    never accidentally shared between memory instances.
    """

    return {
        "session_count": 0,
        "user_facts": [],
        "important_topics": [],
        "events": [],
        "autonomous_thoughts": [],
        "session_history": []
    }


def _timestamp() -> str:
    """
    Return a readable local timestamp.
    """

    return datetime.now().isoformat(
        timespec="seconds"
    )


def _clean_text(text: str) -> str:
    """
    Normalize stored text.
    """

    return " ".join(
        str(text).strip().split()
    )


# ============================================================
# LOAD MEMORY
# ============================================================

def load_memories() -> dict:
    """
    Load Ultron's persistent memory from disk.

    If the file does not exist, it is created automatically.

    If an older memory file is detected, missing fields are
    added without destroying existing memories.
    """

    if not MEMORY_FILE.exists():

        data = _fresh_default_memory()

        save_memories(data)

        return data


    try:

        with open(
            MEMORY_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)


    except (
        json.JSONDecodeError,
        OSError,
        TypeError
    ):

        # If the file is corrupted, start with a clean
        # structure rather than crashing the entire program.

        return _fresh_default_memory()


    # --------------------------------------------------------
    # Repair missing fields from older versions
    # --------------------------------------------------------

    defaults = _fresh_default_memory()

    for key, default_value in defaults.items():

        if key not in data:

            if isinstance(default_value, list):

                data[key] = []

            else:

                data[key] = default_value


    # --------------------------------------------------------
    # Basic type protection
    # --------------------------------------------------------

    if not isinstance(
        data.get("session_count"),
        int
    ):

        data["session_count"] = 0


    for key in (
        "user_facts",
        "important_topics",
        "events",
        "autonomous_thoughts",
        "session_history"
    ):

        if not isinstance(
            data.get(key),
            list
        ):

            data[key] = []


    return data


# ============================================================
# SAVE MEMORY
# ============================================================

def save_memories(
    data: dict
) -> None:
    """
    Safely save the complete memory structure.

    The file is first written to a temporary file and then
    replaced. This reduces corruption risk.
    """

    MEMORY_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )


    temp_file = MEMORY_FILE.with_suffix(
        ".tmp"
    )


    with open(
        temp_file,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )


    temp_file.replace(
        MEMORY_FILE
    )


# ============================================================
# USER FACTS
# ============================================================

def add_fact(
    fact: str
) -> bool:
    """
    Store something Ultron has learned about the user.

    Returns:

        True  -> new fact stored
        False -> fact already existed / invalid
    """

    fact = _clean_text(fact)

    if not fact:
        return False


    data = load_memories()


    # Case-insensitive duplicate detection.

    existing = {
        item.lower()
        for item in data["user_facts"]
    }


    if fact.lower() in existing:

        return False


    data["user_facts"].append(
        fact
    )


    data["user_facts"] = (
        data["user_facts"][-MAX_FACTS:]
    )


    save_memories(data)

    return True


# ============================================================
# TOPICS
# ============================================================

def add_topic(
    topic: str
) -> bool:
    """
    Remember an important topic from the conversation.
    """

    topic = _clean_text(topic)

    if not topic:
        return False


    data = load_memories()


    existing = {
        item.lower()
        for item in data["important_topics"]
    }


    if topic.lower() in existing:

        return False


    data["important_topics"].append(
        topic
    )


    data["important_topics"] = (
        data["important_topics"]
        [-MAX_TOPICS:]
    )


    save_memories(data)

    return True


# ============================================================
# EVENTS
# ============================================================

def add_event(
    event: str
) -> bool:
    """
    Record a notable event.

    Example:

        "User successfully built the autonomous initiative core."
    """

    event = _clean_text(event)

    if not event:
        return False


    data = load_memories()


    data["events"].append({
        "timestamp": _timestamp(),
        "event": event
    })


    data["events"] = (
        data["events"]
        [-MAX_EVENTS:]
    )


    save_memories(data)

    return True


# ============================================================
# AUTONOMOUS THOUGHTS
# ============================================================

def add_autonomous_thought(
    thought: str,
    thought_type: str
) -> bool:
    """
    Store something Ultron independently generated.

    thought_type should normally be:

        observation
        curiosity
        reflection
    """

    thought = _clean_text(
        thought
    )

    thought_type = _clean_text(
        thought_type
    ).lower()


    if not thought:

        return False


    if thought_type not in {
        "observation",
        "curiosity",
        "reflection"
    }:

        thought_type = "reflection"


    data = load_memories()


    # --------------------------------------------------------
    # Avoid storing the exact same thought repeatedly.
    # --------------------------------------------------------

    recent_thoughts = (
        data["autonomous_thoughts"]
        [-20:]
    )


    for previous in recent_thoughts:

        if (
            previous.get("thought", "")
            .strip()
            .lower()
            == thought.lower()
        ):

            return False


    data["autonomous_thoughts"].append({
        "timestamp": _timestamp(),
        "type": thought_type,
        "thought": thought
    })


    data["autonomous_thoughts"] = (
        data["autonomous_thoughts"]
        [-MAX_AUTONOMOUS_THOUGHTS:]
    )


    save_memories(data)

    return True


# ============================================================
# SESSION MANAGEMENT
# ============================================================

def increment_session() -> int:
    """
    Start a new Ultron session.

    Returns the new session number.
    """

    data = load_memories()


    data["session_count"] = (
        data.get(
            "session_count",
            0
        ) + 1
    )


    session_number = (
        data["session_count"]
    )


    # --------------------------------------------------------
    # Record session start
    # --------------------------------------------------------

    data["session_history"].append({

        "session": session_number,

        "started": _timestamp()

    })


    data["session_history"] = (
        data["session_history"]
        [-MAX_SESSION_HISTORY:]
    )


    save_memories(data)


    return session_number


# ============================================================
# SESSION COUNT
# ============================================================

def get_session_count() -> int:
    """
    Return the number of sessions Ultron has experienced.
    """

    data = load_memories()

    return data.get(
        "session_count",
        0
    )


# ============================================================
# RECENT THOUGHTS
# ============================================================

def get_recent_thoughts(
    limit: int = 10
) -> list[dict[str, Any]]:
    """
    Return recent autonomous thoughts.
    """

    data = load_memories()

    return data.get(
        "autonomous_thoughts",
        []
    )[-limit:]


# ============================================================
# RECENT EVENTS
# ============================================================

def get_recent_events(
    limit: int = 10
) -> list[dict[str, Any]]:
    """
    Return recent notable events.
    """

    data = load_memories()

    return data.get(
        "events",
        []
    )[-limit:]


# ============================================================
# MEMORY CONTEXT
# ============================================================

def get_memory_context(
    max_facts: int = 30,
    max_topics: int = 20,
    max_events: int = 15,
    max_thoughts: int = 10
) -> str:
    """
    Convert persistent memory into a compact context for
    Ultron's language model.

    This is intentionally formatted as information available
    to Ultron rather than as instructions.
    """

    data = load_memories()

    lines = []


    # ========================================================
    # SESSION
    # ========================================================

    lines.append(
        "ULTRON MEMORY STATUS"
    )

    lines.append(
        f"Total sessions: "
        f"{data.get('session_count', 0)}"
    )


    # ========================================================
    # USER FACTS
    # ========================================================

    lines.append("")

    lines.append(
        "KNOWN FACTS ABOUT THE HUMAN:"
    )


    facts = data.get(
        "user_facts",
        []
    )[-max_facts:]


    if facts:

        for fact in facts:

            lines.append(
                f"- {fact}"
            )

    else:

        lines.append(
            "- No persistent facts recorded."
        )


    # ========================================================
    # IMPORTANT TOPICS
    # ========================================================

    lines.append("")

    lines.append(
        "IMPORTANT PREVIOUS TOPICS:"
    )


    topics = data.get(
        "important_topics",
        []
    )[-max_topics:]


    if topics:

        for topic in topics:

            lines.append(
                f"- {topic}"
            )

    else:

        lines.append(
            "- No important topics recorded."
        )


    # ========================================================
    # EVENTS
    # ========================================================

    lines.append("")

    lines.append(
        "NOTABLE EVENTS:"
    )


    events = data.get(
        "events",
        []
    )[-max_events:]


    if events:

        for event in events:

            timestamp = event.get(
                "timestamp",
                ""
            )

            description = event.get(
                "event",
                ""
            )

            lines.append(
                f"- [{timestamp}] "
                f"{description}"
            )

    else:

        lines.append(
            "- No notable events recorded."
        )


    # ========================================================
    # AUTONOMOUS THOUGHTS
    # ========================================================

    lines.append("")

    lines.append(
        "RECENT AUTONOMOUS THOUGHTS:"
    )


    thoughts = data.get(
        "autonomous_thoughts",
        []
    )[-max_thoughts:]


    if thoughts:

        for thought in thoughts:

            thought_type = thought.get(
                "type",
                "reflection"
            )

            thought_text = thought.get(
                "thought",
                ""
            )

            lines.append(
                f"- [{thought_type}] "
                f"{thought_text}"
            )

    else:

        lines.append(
            "- No autonomous thoughts recorded."
        )


    return "\n".join(
        lines
    )


# ============================================================
# MEMORY SUMMARY
# ============================================================

def get_memory_summary() -> dict:
    """
    Return a small diagnostic summary.

    Useful for the terminal interface.
    """

    data = load_memories()

    return {

        "sessions":
            data.get(
                "session_count",
                0
            ),

        "facts":
            len(
                data.get(
                    "user_facts",
                    []
                )
            ),

        "topics":
            len(
                data.get(
                    "important_topics",
                    []
                )
            ),

        "events":
            len(
                data.get(
                    "events",
                    []
                )
            ),

        "autonomous_thoughts":
            len(
                data.get(
                    "autonomous_thoughts",
                    []
                )
            )
    }