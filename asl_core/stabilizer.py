"""Module 10: Prediction stabilizer (sliding-window vote + hold-to-confirm + cooldown)."""
from collections import Counter, deque
from dataclasses import dataclass
from typing import Literal

from asl_core.router import Prediction, PredType

State = Literal["IDLE", "HOLDING", "COOLDOWN"]


@dataclass(frozen=True)
class StabilizerResult:
    state: State
    candidate: str | None
    candidate_type: PredType | None
    confidence: float
    hold_progress: float          # 0.0 -> 1.0 while holding
    committed: Prediction | None  # non-None on the exact frame a sign commits


class PredictionStabilizer:
    """Debounces frame-by-frame predictions into clean committed sign events."""

    def __init__(
        self,
        window_size: int = 5,
        hold_time: float = 0.8,
        cooldown_time: float = 1.0,
    ):
        self.window_size = max(1, int(window_size))
        self.hold_time = float(hold_time)
        self.cooldown_time = float(cooldown_time)
        self._window: deque[Prediction | None] = deque(maxlen=self.window_size)
        self.reset()

    def reset(self):
        self._window.clear()
        self.state: State = "IDLE"
        self._hold_label: str | None = None
        self._hold_type: PredType | None = None
        self._hold_start: float | None = None
        self._cooldown_until: float = 0.0
        self._last_committed: str | None = None

    def _smoothed(self) -> Prediction | None:
        """Majority vote over the sliding window (including None for no-hand/low-conf)."""
        if not self._window:
            return None
        keys = [p.label if p is not None else None for p in self._window]
        top_label, count = Counter(keys).most_common(1)[0]
        if top_label is None or count < (len(self._window) // 2 + 1):
            return None
        matching = [p for p in self._window if p is not None and p.label == top_label]
        avg_conf = sum(p.confidence for p in matching) / len(matching)
        return Prediction(top_label, avg_conf, matching[-1].pred_type)

    def update(self, pred: Prediction | None, now: float) -> StabilizerResult:
        """Feed one frame's Prediction (or None) at timestamp `now` (seconds)."""
        self._window.append(pred)
        smooth = self._smoothed()

        # 1. COOLDOWN: wait until cooldown expires OR hand leaves / sign changes
        if self.state == "COOLDOWN":
            if smooth is None:
                # Hand removed -> immediately ready (enables double letters)
                self.state = "IDLE"
                self._last_committed = None
                return StabilizerResult("IDLE", None, None, 0.0, 0.0, None)

            if smooth.label != self._last_committed:
                # Switched to a different sign -> start holding it right away
                self.state = "HOLDING"
                self._hold_label = smooth.label
                self._hold_type = smooth.pred_type
                self._hold_start = now
                self._last_committed = None
                return StabilizerResult("HOLDING", smooth.label, smooth.pred_type, smooth.confidence, 0.0, None)

            if now >= self._cooldown_until:
                # Cooldown finished while still holding the same sign -> allow re-hold
                self.state = "HOLDING"
                self._hold_label = smooth.label
                self._hold_type = smooth.pred_type
                self._hold_start = now
                self._last_committed = None
                return StabilizerResult("HOLDING", smooth.label, smooth.pred_type, smooth.confidence, 0.0, None)

            return StabilizerResult("COOLDOWN", smooth.label, smooth.pred_type, smooth.confidence, 0.0, None)

        # 2. No stable sign -> IDLE
        if smooth is None:
            self.state = "IDLE"
            self._hold_label = None
            self._hold_type = None
            self._hold_start = None
            return StabilizerResult("IDLE", None, None, 0.0, 0.0, None)

        # 3. New sign or first frame of a sign -> start HOLDING
        if self.state == "IDLE" or smooth.label != self._hold_label:
            self.state = "HOLDING"
            self._hold_label = smooth.label
            self._hold_type = smooth.pred_type
            self._hold_start = now
            return StabilizerResult("HOLDING", smooth.label, smooth.pred_type, smooth.confidence, 0.0, None)

        # 4. Same sign still held -> check timer
        elapsed = now - (self._hold_start if self._hold_start is not None else now)
        progress = 1.0 if self.hold_time <= 0 else min(1.0, max(0.0, elapsed / self.hold_time))

        if elapsed >= self.hold_time:
            committed = Prediction(smooth.label, smooth.confidence, smooth.pred_type)
            self.state = "COOLDOWN"
            self._cooldown_until = now + self.cooldown_time
            self._last_committed = smooth.label
            self._hold_label = None
            self._hold_type = None
            self._hold_start = None
            return StabilizerResult("COOLDOWN", smooth.label, smooth.pred_type, smooth.confidence, 1.0, committed)

        return StabilizerResult("HOLDING", smooth.label, smooth.pred_type, smooth.confidence, progress, None)