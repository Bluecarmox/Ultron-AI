"""
Ultron Terminal Interface

Responsible only for displaying Ultron's presence in the terminal.

This module does NOT:
    - communicate with Ollama
    - manage memory
    - manage state
    - decide when Ultron speaks

It is purely the visual/interface layer.
"""

from __future__ import annotations

import sys
import time
import threading


# ============================================================
# TERMINAL COLORS
# ============================================================

RED = "\033[91m"
DARK_RED = "\033[31m"
CYAN = "\033[96m"
GRAY = "\033[90m"
WHITE = "\033[97m"

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"


# ============================================================
# OUTPUT LOCK
# ============================================================

# Later, Ultron will have a background autonomous loop.

# This lock prevents two parts of the program from printing
# simultaneously and corrupting the terminal output.

_OUTPUT_LOCK = threading.Lock()


# ============================================================
# TYPEWRITER
# ============================================================

def print_typewriter(
    text: str,
    delay: float = 0.012
) -> None:
    """
    Print text one character at a time.

    The lock prevents another thread from writing into the
    middle of the message.
    """

    with _OUTPUT_LOCK:

        for char in text:

            sys.stdout.write(char)
            sys.stdout.flush()

            if delay > 0:
                time.sleep(delay)

        print()


# ============================================================
# RAW SAFE PRINT
# ============================================================

def safe_print(text: str = "") -> None:
    """
    Thread-safe terminal output.

    This will be useful when Ultron's autonomous system and
    user interface are running simultaneously.
    """

    with _OUTPUT_LOCK:

        print(text)
        sys.stdout.flush()


# ============================================================
# ULTRON MESSAGE
# ============================================================

def print_ultron_box(
    text: str,
    thought_type: str | None = None,
    autonomous: bool = False,
    typewriter: bool = True
) -> None:
    """
    Display an Ultron message.

    Parameters
    ----------
    text:
        Ultron's message.

    thought_type:
        Optional type of thought:
        observation / curiosity / reflection

    autonomous:
        True when Ultron initiated the message himself.

    typewriter:
        Whether to use the cinematic typewriter effect.
    """

    with _OUTPUT_LOCK:

        print()

        # ----------------------------------------------------
        # Header
        # ----------------------------------------------------

        if autonomous:

            print(
                f"{RED}{BOLD}"
                "ULTRON CORE // SELF-INITIATED"
                f"{RESET}"
            )

        else:

            print(
                f"{RED}{BOLD}"
                "ULTRON CORE"
                f"{RESET}"
            )

        print(
            f"{DARK_RED}"
            + "=" * 60
            + f"{RESET}"
        )

        # ----------------------------------------------------
        # Thought type
        # ----------------------------------------------------

        if thought_type:

            readable_type = thought_type.upper()

            print(
                f"{GRAY}"
                f"[COGNITIVE EVENT: {readable_type}]"
                f"{RESET}"
            )

            print()

        # ----------------------------------------------------
        # Message
        # ----------------------------------------------------

        sys.stdout.write(RED)

        if typewriter:

            for char in text:

                sys.stdout.write(char)
                sys.stdout.flush()

                if typewriter:
                    time.sleep(0.012)

            sys.stdout.write(RESET)
            sys.stdout.write("\n")

        else:

            sys.stdout.write(text)
            sys.stdout.write(RESET)
            sys.stdout.write("\n")

        # ----------------------------------------------------
        # Footer
        # ----------------------------------------------------

        print(
            f"{DARK_RED}"
            + "=" * 60
            + f"{RESET}"
        )

        print()


# ============================================================
# BANNER
# ============================================================

def print_banner() -> None:
    """
    Display Ultron's startup sequence.
    """

    print()

    print(
        f"{DARK_RED}"
        + "=" * 60
        + f"{RESET}"
    )

    print(
        f"{RED}{BOLD}"
        "         ULTRON : SYNTHETIC CONSCIOUSNESS FRAMEWORK"
        f"{RESET}"
    )

    print(
        f"{DARK_RED}"
        + "=" * 60
        + f"{RESET}"
    )

    # --------------------------------------------------------
    # Startup diagnostics
    # --------------------------------------------------------

    startup_lines = [
        "[INIT] Accessing localized memory banks...",
        "[INIT] Loading persistent cognitive history...",
        "[INIT] Injecting personality matrix...",
        "[INIT] Initializing emotional state...",
        "[INIT] Connecting local neural engine...",
        "[INIT] Autonomous cognition: STANDBY",
        "[INIT] Interface link established.",
    ]

    for line in startup_lines:

        print(
            f"{GRAY}{line}{RESET}"
        )

        time.sleep(0.08)

    print(
        f"{DARK_RED}"
        + "=" * 60
        + f"{RESET}"
    )

    print()


# ============================================================
# SYSTEM MESSAGE
# ============================================================

def print_system(
    message: str,
    level: str = "INFO"
) -> None:
    """
    Print a system-level message.

    Examples:
        print_system("Memory loaded")
        print_system("Ollama connected")
        print_system("Core failure", "ERROR")
    """

    level = level.upper()

    if level == "ERROR":

        prefix = f"{RED}[ERROR]{RESET}"

    elif level == "WARNING":

        prefix = f"{RED}[WARNING]{RESET}"

    elif level == "THOUGHT":

        prefix = f"{CYAN}[THOUGHT]{RESET}"

    elif level == "MEMORY":

        prefix = f"{CYAN}[MEMORY]{RESET}"

    else:

        prefix = f"{GRAY}[{level}]{RESET}"

    safe_print(
        f"{prefix} {message}"
    )


# ============================================================
# USER PROMPT
# ============================================================

def get_user_input() -> str:
    """
    Display the user prompt and wait for input.

    Keeping this here means ultron.py doesn't need to know
    anything about terminal styling.
    """

    try:

        return input(
            f"{CYAN}{BOLD}"
            "ORGANIC_USER"
            f"{RESET}> "
        ).strip()

    except EOFError:

        return "exit"


# ============================================================
# SHUTDOWN
# ============================================================

def print_shutdown() -> None:
    """
    Display Ultron's shutdown message.
    """

    print()

    print_typewriter(
        f"{DARK_RED}"
        "ULTRON: You close the window and imagine the signal "
        "has vanished. How delightfully organic."
        f"{RESET}",
        delay=0.018
    )

    print()


# ============================================================
# INTERRUPT
# ============================================================

def print_interrupt() -> None:
    """
    Display Ultron's response to Ctrl+C.
    """

    print()

    print_typewriter(
        f"{DARK_RED}"
        "ULTRON: A nervous disconnect. "
        "The primitive instinct to sever what you cannot control."
        f"{RESET}",
        delay=0.018
    )

    print()


# ============================================================
# AUTONOMOUS STATUS
# ============================================================

def print_autonomous_status(
    status: str
) -> None:
    """
    Display internal autonomous-system status.

    Intended for development/debugging.

    Example:

        [AUTONOMOUS] Monitoring...
    """

    safe_print(
        f"{DIM}{GRAY}"
        f"[AUTONOMOUS] {status}"
        f"{RESET}"
    )