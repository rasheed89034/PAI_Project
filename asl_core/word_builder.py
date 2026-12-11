"""Module 10: Hybrid word builder for letters, numbers, and static words."""
from asl_core.router import Prediction


class WordBuilder:
    """Builds a transcript from committed letter/number/word predictions."""

    def __init__(self, word_pause_time: float = 2.0):
        self.word_pause_time = float(word_pause_time)
        self.finalized: list[str] = []   # completed words/tokens
        self.current: str = ""           # in-progress spelled letters/numbers
        self._no_hand_since: float | None = None

    @property
    def text(self) -> str:
        """Full formed text ready for display or TTS."""
        parts = list(self.finalized)
        if self.current:
            parts.append(self.current)
        return " ".join(parts)

    def commit(self, pred: Prediction, now: float) -> str | None:
        """Apply a committed prediction. Returns a finalized word if one completed."""
        self._no_hand_since = None
        if pred.pred_type == "word":
            # Flush any in-progress spelled letters first
            if self.current:
                self.finalized.append(self.current)
                self.current = ""
            word = pred.label.upper()
            self.finalized.append(word)
            return word

        # Letter or number -> append to current buffer
        self.current += pred.label.upper()
        return None

    def tick(self, hand_present: bool, now: float) -> str | None:
        """Call each frame to auto-finalize the current spelled word after a pause."""
        if hand_present:
            self._no_hand_since = None
            return None

        if not self.current:
            self._no_hand_since = None
            return None

        if self._no_hand_since is None:
            self._no_hand_since = now
            return None

        if now - self._no_hand_since >= self.word_pause_time:
            word = self.current
            self.finalized.append(word)
            self.current = ""
            self._no_hand_since = None
            return word
        return None

    def space(self) -> str | None:
        """Manually finalize the current buffer (Space button)."""
        if self.current:
            word = self.current
            self.finalized.append(word)
            self.current = ""
            self._no_hand_since = None
            return word
        return None

    def backspace(self):
        """Delete last character of current buffer, or last finalized word."""
        if self.current:
            self.current = self.current[:-1]
        elif self.finalized:
            self.finalized.pop()

    def clear(self):
        """Clear all text (Clear button)."""
        self.finalized.clear()
        self.current = ""
        self._no_hand_since = None