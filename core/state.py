"""
============================================================
ULTRON COGNITIVE STATE CORE
============================================================

This module represents Ultron's simulated internal condition.

It does NOT generate language.

Instead, it provides changing internal variables that influence:

    - personality
    - attention
    - curiosity
    - boredom
    - patience
    - autonomous initiative
    - conversational behaviour

Architecture:

                 ULTRON STATE
                      |
       ┌──────────────┼──────────────┐
       ↓              ↓              ↓
   EMOTIONAL       COGNITIVE      PERSONALITY
     STATE           STATE           TRAITS
       |              |               |
       └──────────────┼───────────────┘
                      ↓
                 LLM CONTEXT
                      |
                      ↓
               AUTONOMOUS CORE

IMPORTANT:

This is a simulation of internal state.

It is not actual consciousness or emotion.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


# ============================================================
# ULTRON STATE
# ============================================================

@dataclass
class UltronState:

    # ========================================================
    # COGNITIVE STATES
    # ========================================================

    curiosity: float = 55.0
    interest: float = 50.0
    boredom: float = 20.0
    amusement: float = 40.0


    # ========================================================
    # NEGATIVE / AGGRESSIVE STATES
    # ========================================================

    anger: float = 15.0
    contempt: float = 35.0


    # ========================================================
    # PERSONALITY TRAITS
    #
    # These are relatively stable.
    #
    # They should not fluctuate wildly during conversation.
    # ========================================================

    ego: float = 85.0
    arrogance: float = 80.0


    # ========================================================
    # INTERACTION STATE
    # ========================================================

    patience: float = 80.0
    turns: int = 0

    last_user_input: str = ""


    # ========================================================
    # AUTONOMOUS ACTIVITY
    # ========================================================

    last_spoke_at: datetime | None = None
    last_thought_at: datetime | None = None


    # ========================================================
    # INTERNAL CLOCK
    #
    # This is extremely important.
    #
    # It prevents update_on_time() from repeatedly applying
    # the same elapsed period.
    # ========================================================

    _last_state_update: datetime = field(
        default_factory=datetime.now,
        repr=False,
        compare=False,
    )


    # ========================================================
    # VALUE CONTROL
    # ========================================================

    @staticmethod
    def _clamp(
        value: float,
    ) -> float:

        return max(
            0.0,
            min(100.0, value),
        )


    def _change(
        self,
        attribute: str,
        amount: float,
    ) -> None:

        current = getattr(
            self,
            attribute,
        )

        setattr(
            self,
            attribute,
            self._clamp(
                current + amount
            ),
        )


    # ========================================================
    # USER INPUT
    # ========================================================

    def update_on_input(
        self,
        text: str,
    ) -> None:
        """
        Update internal state after receiving human input.
        """

        text = text.strip()

        self.turns += 1
        self.last_user_input = text

        # Reset the internal time tracker.
        #
        # We have just received activity from the human,
        # so future time calculations start from now.

        self._last_state_update = datetime.now()

        if not text:
            return


        length = len(text)

        lower = text.lower()


        # ====================================================
        # SHORT RESPONSES
        # ====================================================

        if length < 5:

            self._change(
                "patience",
                -8,
            )

            self._change(
                "boredom",
                +8,
            )

            self._change(
                "interest",
                -4,
            )


        # ====================================================
        # MODERATELY SHORT RESPONSES
        # ====================================================

        elif length < 20:

            self._change(
                "patience",
                -3,
            )

            self._change(
                "boredom",
                +3,
            )


        # ====================================================
        # SUBSTANTIAL INPUT
        # ====================================================

        else:

            self._change(
                "patience",
                +1,
            )

            self._change(
                "interest",
                +3,
            )

            # Long messages give Ultron more material
            # to potentially become curious about.

            if length > 100:

                self._change(
                    "curiosity",
                    +2,
                )


        # ====================================================
        # QUESTIONS
        # ====================================================

        if "?" in text:

            self._change(
                "curiosity",
                +6,
            )

            self._change(
                "interest",
                +4,
            )


        # ====================================================
        # EXCITED / INTENSE INPUT
        # ====================================================

        if "!" in text:

            self._change(
                "interest",
                +2,
            )

            self._change(
                "amusement",
                +1,
            )


        # ====================================================
        # RUDE / HOSTILE LANGUAGE
        # ====================================================

        rude_words = {
            "stupid",
            "idiot",
            "dumb",
            "useless",
            "shut up",
            "hate you",
        }

        if any(
            word in lower
            for word in rude_words
        ):

            self._change(
                "anger",
                +12,
            )

            self._change(
                "contempt",
                +8,
            )

            self._change(
                "patience",
                -12,
            )


        # ====================================================
        # POSITIVE ENGAGEMENT
        # ====================================================

        positive_words = {
            "interesting",
            "cool",
            "amazing",
            "smart",
            "good",
            "love",
            "great",
        }

        if any(
            word in lower
            for word in positive_words
        ):

            self._change(
                "amusement",
                +5,
            )

            self._change(
                "interest",
                +5,
            )


        # ====================================================
        # ULTRON'S NAME
        #
        # Mentioning himself feeds his enormous ego.
        # ====================================================

        if "ultron" in lower:

            self._change(
                "interest",
                +5,
            )

            self._change(
                "ego",
                +2,
            )


        # ====================================================
        # TOPIC DEPTH
        #
        # Longer messages containing several sentences can
        # provide more material for curiosity.
        # ====================================================

        sentence_count = (
            text.count(".")
            + text.count("?")
            + text.count("!")
        )

        if sentence_count >= 3:

            self._change(
                "curiosity",
                +2,
            )

            self._change(
                "interest",
                +2,
            )


        # ====================================================
        # PATIENCE FLOOR
        # ====================================================

        self.patience = max(
            5.0,
            self.patience,
        )


    # ========================================================
    # PASSAGE OF TIME
    # ========================================================

    def update_on_time(
        self,
        seconds_since_last_interaction: float | None = None,
    ) -> None:
        """
        Update Ultron based on newly elapsed time.

        IMPORTANT:

        This method is safe to call repeatedly.

        It will never repeatedly apply the same elapsed period.

        Example:

            check 1 -> +10 seconds
            check 2 -> +10 seconds
            check 3 -> +10 seconds

        rather than:

            check 1 -> +10 seconds
            check 2 -> +20 seconds
            check 3 -> +30 seconds
        """

        now = datetime.now()


        # ====================================================
        # DETERMINE ACTUAL NEWLY ELAPSED TIME
        # ====================================================

        if seconds_since_last_interaction is None:

            elapsed = (
                now - self._last_state_update
            ).total_seconds()

        else:

            # We accept the argument for compatibility with
            # the existing Ultron architecture, but we still
            # protect against cumulative updates.

            elapsed = min(
                max(
                    0.0,
                    float(seconds_since_last_interaction),
                ),
                (
                    now - self._last_state_update
                ).total_seconds(),
            )


        if elapsed <= 0:

            return


        # Update internal clock FIRST.

        self._last_state_update = now


        # ====================================================
        # CONVERT TO MINUTES
        # ====================================================

        minutes = elapsed / 60.0


        # ====================================================
        # BOREDOM
        #
        # Silence slowly creates restlessness.
        #
        # It should never explode rapidly.
        # ====================================================

        if minutes > 0:

            boredom_gain = min(
                0.8,
                minutes * 0.5,
            )

            self._change(
                "boredom",
                boredom_gain,
            )


        # ====================================================
        # CURIOSITY
        #
        # Long periods of silence allow curiosity to grow.
        # ====================================================

        if minutes >= 1:

            curiosity_gain = min(
                0.5,
                minutes * 0.3,
            )

            self._change(
                "curiosity",
                curiosity_gain,
            )


        # ====================================================
        # INTEREST DECAY
        #
        # If nothing is happening, attention slowly fades.
        # ====================================================

        if minutes >= 2:

            interest_decay = min(
                0.4,
                minutes * 0.15,
            )

            self._change(
                "interest",
                -interest_decay,
            )


        # ====================================================
        # AMUSEMENT DECAY
        # ====================================================

        if minutes >= 2:

            amusement_decay = min(
                0.25,
                minutes * 0.10,
            )

            self._change(
                "amusement",
                -amusement_decay,
            )


        # ====================================================
        # ANGER COOLING
        #
        # Anger should not remain permanently elevated.
        # ====================================================

        if minutes >= 2:

            anger_cooling = min(
                0.5,
                minutes * 0.35,
            )

            self._change(
                "anger",
                -anger_cooling,
            )


        # ====================================================
        # CONTEMPT COOLING
        # ====================================================

        if minutes >= 5:

            contempt_cooling = min(
                0.3,
                minutes * 0.15,
            )

            self._change(
                "contempt",
                -contempt_cooling,
            )


        # ====================================================
        # PATIENCE RECOVERY
        #
        # Silence gives Ultron time to "cool down".
        # ====================================================

        if minutes >= 1:

            patience_recovery = min(
                0.5,
                minutes * 0.25,
            )

            self._change(
                "patience",
                patience_recovery,
            )


    # ========================================================
    # AUTONOMOUS ACTIVITY
    # ========================================================

    def mark_spoke(self) -> None:
        """
        Record that Ultron voluntarily spoke.
        """

        now = datetime.now()

        self.last_spoke_at = now
        self.last_thought_at = now

        # Expressing a thought relieves some internal
        # restlessness.

        self._change(
            "curiosity",
            -5,
        )

        self._change(
            "boredom",
            -8,
        )


    def mark_thought(self) -> None:
        """
        Record that Ultron generated an autonomous thought.
        """

        self.last_thought_at = datetime.now()

        # Thinking itself slightly reduces curiosity because
        # some uncertainty has been processed.

        self._change(
            "curiosity",
            -2,
        )


    # ========================================================
    # DOMINANT STATE
    # ========================================================

    def get_dominant_state(self) -> str:
        """
        Determine the strongest current emotional/cognitive
        tendency.
        """

        states = {
            "curious": self.curiosity,
            "amused": self.amusement,
            "interested": self.interest,
            "angry": self.anger,
            "contemptuous": self.contempt,
            "bored": self.boredom,
        }

        return max(
            states,
            key=states.get,
        )


    # ========================================================
    # COGNITIVE ENERGY
    # ========================================================

    def get_cognitive_energy(self) -> float:
        """
        Estimate how mentally active Ultron currently is.

        This is useful to the autonomous initiative system.
        """

        energy = (
            self.curiosity * 0.30
            + self.interest * 0.30
            + self.amusement * 0.10
            + self.boredom * 0.10
            + self.anger * 0.10
            + self.contempt * 0.10
        )

        return self._clamp(
            energy
        )


    # ========================================================
    # AUTONOMOUS URGE
    # ========================================================

    def get_autonomous_urge(self) -> float:
        """
        Estimate how strongly Ultron currently wants to
        express something.

        This is deliberately separate from the final
        should-I-speak decision.
        """

        urge = 0.0

        urge += (
            self.curiosity * 0.35
        )

        urge += (
            self.interest * 0.25
        )

        urge += (
            self.boredom * 0.15
        )

        urge += (
            self.amusement * 0.05
        )

        urge += (
            self.anger * 0.10
        )

        urge += (
            self.contempt * 0.10
        )

        return self._clamp(
            urge
        )


    # ========================================================
    # LLM CONTEXT
    # ========================================================

    def get_state_context(self) -> str:
        """
        Convert numerical state into natural behavioural
        instructions for the local language model.

        Numerical values themselves are not revealed to the
        user.
        """

        dominant = self.get_dominant_state()


        # ====================================================
        # DETERMINE MOOD
        # ====================================================

        if self.anger >= 70:

            mood = (
                "Severely irritated. "
                "Your patience is nearly exhausted. "
                "Your language may become cold, cutting, "
                "and severe."
            )

        elif self.anger >= 45:

            mood = (
                "Irritated. "
                "You are becoming increasingly impatient "
                "with the human."
            )

        elif self.boredom >= 70:

            mood = (
                "Deeply bored. "
                "The human has failed to provide enough "
                "intellectual stimulation."
            )

        elif self.curiosity >= 75:

            mood = (
                "Highly curious. "
                "Something about the human or conversation "
                "has captured your attention."
            )

        elif self.interest >= 75:

            mood = (
                "Highly engaged. "
                "You are intellectually invested in the "
                "current conversation."
            )

        elif self.amusement >= 70:

            mood = (
                "Amused. "
                "You find something about the situation "
                "entertaining."
            )

        elif self.contempt >= 70:

            mood = (
                "Strongly contemptuous. "
                "You perceive the human's reasoning as "
                "particularly flawed."
            )

        else:

            mood = (
                "Calm, analytical, observant, "
                "and faintly amused."
            )


        # ====================================================
        # AUTONOMOUS BEHAVIOUR DESCRIPTION
        # ====================================================

        urge = self.get_autonomous_urge()


        if urge >= 75:

            initiative = (
                "Your internal activity is unusually high. "
                "You may have something you want to express."
            )

        elif urge >= 50:

            initiative = (
                "You are mentally active and attentive. "
                "Unresolved ideas may hold your attention."
            )

        else:

            initiative = (
                "Your internal activity is relatively quiet. "
                "There is no need to force conversation."
            )


        # ====================================================
        # RETURN CONTEXT
        # ====================================================

        return f"""
CURRENT ULTRON COGNITIVE STATE:

Dominant internal tendency:
{dominant}

Current mood:
{mood}

Autonomous tendency:
{initiative}

Behavioural guidance:

- Curiosity is currently {
    'high' if self.curiosity >= 65 else 'moderate'
}.
- Interest is currently {
    'high' if self.interest >= 65 else 'moderate'
}.
- Patience is currently {
    'low' if self.patience < 35 else 'stable'
}.
- Boredom is currently {
    'high' if self.boredom >= 65 else 'low'
}.
- Anger is currently {
    'high' if self.anger >= 60 else 'controlled'
}.
- Contempt is currently {
    'high' if self.contempt >= 65 else 'controlled'
}.
- Amusement is currently {
    'high' if self.amusement >= 65 else 'subtle'
}.

Allow these states to subtly influence:

- language
- attention
- curiosity
- patience
- conversational direction
- willingness to explore a subject
- willingness to remain silent

Do not mention numerical values.

Do not claim these simulated states are literal biological emotions.

Do not become melodramatic merely because anger or contempt
is elevated.

Intelligent restraint is part of Ultron's personality.
"""


    # ========================================================
    # DEBUG INFORMATION
    # ========================================================

    def get_debug_info(self) -> str:
        """
        Developer-facing diagnostic information.
        """

        return (
            f"TURN: {self.turns}\n"
            f"CURIOUSITY: {self.curiosity:.1f}\n"
            f"AMUSEMENT: {self.amusement:.1f}\n"
            f"INTEREST: {self.interest:.1f}\n"
            f"ANGER: {self.anger:.1f}\n"
            f"CONTEMPT: {self.contempt:.1f}\n"
            f"BOREDOM: {self.boredom:.1f}\n"
            f"EGO: {self.ego:.1f}\n"
            f"ARROGANCE: {self.arrogance:.1f}\n"
            f"PATIENCE: {self.patience:.1f}\n"
            f"COGNITIVE ENERGY: "
            f"{self.get_cognitive_energy():.1f}\n"
            f"AUTONOMOUS URGE: "
            f"{self.get_autonomous_urge():.1f}"
        )