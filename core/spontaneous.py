"""
============================================================
ULTRON AUTONOMOUS INITIATIVE CORE
============================================================

This module determines whether Ultron should voluntarily
initiate a thought.

The important distinction is:

    TIMER ≠ REASON

The timer merely gives Ultron opportunities to evaluate
itself.

The actual decision is influenced by:

    MEMORY
       +
    STATE
       +
    TIME
       +
    RECENT ACTIVITY
       +
    INTERNAL TENDENCIES
       |
       v
    "SHOULD I SPEAK?"
       |
    ┌──┴──┐
    NO   YES
    │      │
 SILENCE  THINK
           │
     ┌─────┼─────┐
     ↓     ↓     ↓
 OBSERVE CURIOUS REFLECT

============================================================
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


# ============================================================
# CONFIGURATION
# ============================================================

# Ultron normally waits at least this long before considering
# an unsolicited interruption.
MIN_SILENCE_SECONDS = 60


# Minimum time between two autonomous utterances.
MIN_THOUGHT_INTERVAL = 120


# Maximum useful contribution of silence to the decision.
#
# Silence matters, but silence alone should NEVER guarantee
# speech.
MAX_SILENCE_PRESSURE = 20.0


# ============================================================
# THOUGHT TYPES
# ============================================================

THOUGHT_TYPES = (
    "observation",
    "curiosity",
    "reflection",
)


# ============================================================
# DECISION OBJECT
# ============================================================

@dataclass
class InitiativeDecision:
    """
    Represents Ultron's autonomous decision.

    should_speak:
        True if Ultron decided to interrupt the silence.

    thought_type:
        observation
        curiosity
        reflection

    reason:
        Developer-facing explanation of the decision.
    """

    should_speak: bool

    thought_type: Optional[str] = None

    reason: str = ""


# ============================================================
# TIME HELPERS
# ============================================================

def seconds_since(
    timestamp: Optional[datetime],
) -> float:
    """
    Return the number of seconds since a timestamp.

    If no timestamp exists, return 0.
    """

    if timestamp is None:

        return 0.0

    return max(
        0.0,
        (
            datetime.now() - timestamp
        ).total_seconds(),
    )


def get_silence_duration(
    last_user_activity: Optional[datetime],
) -> float:
    """
    Return how long the human has been silent.
    """

    return seconds_since(
        last_user_activity
    )


# ============================================================
# THOUGHT TYPE SELECTION
# ============================================================

def choose_thought_type(
    state,
) -> str:
    """
    Determine what kind of thought Ultron is most likely
    to initiate.

    This depends on the current simulated cognitive state.
    """

    curiosity = state.curiosity
    interest = state.interest
    boredom = state.boredom
    amusement = state.amusement
    anger = state.anger
    contempt = state.contempt

    weights = {
        "observation": 1.0,
        "curiosity": 1.0,
        "reflection": 1.0,
    }

    # --------------------------------------------------------
    # CURIOUS ULTRON
    # --------------------------------------------------------

    if curiosity >= 60:

        weights["curiosity"] += 4.0

    if curiosity >= 80:

        weights["curiosity"] += 3.0


    # --------------------------------------------------------
    # INTERESTED ULTRON
    # --------------------------------------------------------

    if interest >= 60:

        weights["observation"] += 3.0

    if interest >= 80:

        weights["observation"] += 2.0


    # --------------------------------------------------------
    # BORED ULTRON
    # --------------------------------------------------------

    if boredom >= 60:

        weights["reflection"] += 3.0


    if boredom >= 80:

        weights["reflection"] += 3.0


    # --------------------------------------------------------
    # AMUSED ULTRON
    # --------------------------------------------------------

    if amusement >= 60:

        weights["observation"] += 2.0


    # --------------------------------------------------------
    # ANGRY / CONTEMPTUOUS ULTRON
    # --------------------------------------------------------

    if anger >= 60:

        weights["observation"] += 2.0


    if contempt >= 60:

        weights["reflection"] += 2.0


    # --------------------------------------------------------
    # Weighted random selection.
    # --------------------------------------------------------

    choices = list(
        weights.keys()
    )

    probabilities = list(
        weights.values()
    )

    return random.choices(
        choices,
        weights=probabilities,
        k=1,
    )[0]


# ============================================================
# COGNITIVE PRESSURE
# ============================================================

def calculate_cognitive_pressure(
    state,
    silence_seconds: float,
) -> float:
    """
    Calculate simulated internal pressure to speak.

    This is deliberately NOT consciousness.

    It is a behavioural simulation that combines multiple
    variables rather than simply using a random timer.
    """

    pressure = 0.0

    # --------------------------------------------------------
    # Curiosity
    #
    # Curiosity is one of the strongest reasons to speak.
    # --------------------------------------------------------

    pressure += (
        state.curiosity * 0.30
    )


    # --------------------------------------------------------
    # Interest
    # --------------------------------------------------------

    pressure += (
        state.interest * 0.25
    )


    # --------------------------------------------------------
    # Boredom
    #
    # Boredom creates a desire for stimulation.
    # --------------------------------------------------------

    pressure += (
        state.boredom * 0.15
    )


    # --------------------------------------------------------
    # Amusement
    # --------------------------------------------------------

    pressure += (
        state.amusement * 0.05
    )


    # --------------------------------------------------------
    # Anger
    #
    # Anger should have influence, but not dominate.
    # --------------------------------------------------------

    pressure += (
        state.anger * 0.08
    )


    # --------------------------------------------------------
    # Contempt
    # --------------------------------------------------------

    pressure += (
        state.contempt * 0.05
    )


    # --------------------------------------------------------
    # Silence
    #
    # Longer silence increases the opportunity for thought,
    # but its influence is capped.
    # --------------------------------------------------------

    silence_minutes = (
        silence_seconds / 60.0
    )

    silence_pressure = min(
        silence_minutes * 2.0,
        MAX_SILENCE_PRESSURE,
    )

    pressure += silence_pressure


    return pressure


# ============================================================
# SHOULD ULTRON SPEAK?
# ============================================================

def should_ultron_speak(
    state,
    last_user_activity: Optional[datetime],
    last_autonomous_thought: Optional[datetime] = None,
) -> InitiativeDecision:
    """
    Decide whether Ultron should voluntarily speak.

    SILENCE IS THE DEFAULT.

    A timer alone is never enough.
    """

    # ========================================================
    # 1. MEASURE SILENCE
    # ========================================================

    silence = get_silence_duration(
        last_user_activity
    )


    # ========================================================
    # 2. CHECK AUTONOMOUS COOLDOWN
    # ========================================================

    if last_autonomous_thought is not None:

        since_thought = seconds_since(
            last_autonomous_thought
        )

        if since_thought < MIN_THOUGHT_INTERVAL:

            return InitiativeDecision(
                should_speak=False,
                reason=(
                    "Autonomous thought cooldown "
                    "is active."
                ),
            )


    # ========================================================
    # 3. NOT ENOUGH SILENCE
    # ========================================================

    if silence < MIN_SILENCE_SECONDS:

        return InitiativeDecision(
            should_speak=False,
            reason=(
                "Insufficient silence for autonomous "
                "initiative."
            ),
        )


    # ========================================================
    # 4. CALCULATE INTERNAL PRESSURE
    # ========================================================

    pressure = calculate_cognitive_pressure(
        state,
        silence,
    )


    # ========================================================
    # 5. LOW PRESSURE = SILENCE
    # ========================================================

    if pressure < 35:

        return InitiativeDecision(
            should_speak=False,
            reason=(
                f"Cognitive pressure too low "
                f"({pressure:.1f})."
            ),
        )


    # ========================================================
    # 6. MEDIUM PRESSURE
    #
    # Ultron may still decide that silence is preferable.
    # ========================================================

    if pressure < 55:

        # 35-55 is deliberately uncertain.
        #
        # Most of the time Ultron remains silent.

        if random.random() < 0.65:

            return InitiativeDecision(
                should_speak=False,
                reason=(
                    f"Pressure sufficient but Ultron "
                    f"preferred silence ({pressure:.1f})."
                ),
            )


    # ========================================================
    # 7. HIGH PRESSURE
    #
    # Ultron has enough internal reason to speak.
    # ========================================================

    thought_type = choose_thought_type(
        state
    )


    return InitiativeDecision(
        should_speak=True,
        thought_type=thought_type,
        reason=(
            f"Cognitive pressure reached "
            f"{pressure:.1f}. "
            f"Thought type: {thought_type}."
        ),
    )


# ============================================================
# LEGACY COMPATIBILITY
# ============================================================

def check_spontaneous_glitch() -> str | None:
    """
    Compatibility function for older versions of Ultron.

    The old architecture generated fake random system
    glitches.

    The new architecture does NOT do that.

    Autonomous behaviour is handled through:

        should_ultron_speak()

    Therefore this function intentionally returns None.
    """

    return None