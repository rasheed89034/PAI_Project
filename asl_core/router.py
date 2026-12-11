"""Module 9: Mode router combining alphanumeric and word ONNX models."""
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from asl_core.features import NoHandError, build_features
from asl_core.models import ONNXSignModel

Mode = Literal["letters", "numbers", "alphanumeric", "words", "auto"]
PredType = Literal["letter", "number", "word"]


@dataclass(frozen=True)
class Prediction:
    label: str
    confidence: float
    pred_type: PredType


class SignRouter:
    """Routes landmark frames to Model A (alphanumeric) and/or Model B (words)."""

    def __init__(
        self,
        alpha_model: ONNXSignModel,
        word_model: ONNXSignModel,
        alpha_threshold: float = 0.75,
        word_threshold: float = 0.70,
    ):
        self.alpha_model = alpha_model
        self.word_model = word_model
        self.alpha_threshold = alpha_threshold
        self.word_threshold = word_threshold

        self._letter_labels = {lbl for lbl in alpha_model.labels if lbl.isalpha()}
        self._number_labels = {lbl for lbl in alpha_model.labels if lbl.isdigit()}

    @classmethod
    def from_dir(
        cls,
        models_root: str | Path = "models",
        alpha_threshold: float = 0.75,
        word_threshold: float = 0.70,
    ) -> "SignRouter":
        root = Path(models_root)
        return cls(
            alpha_model=ONNXSignModel(root / "alphanumeric"),
            word_model=ONNXSignModel(root / "words"),
            alpha_threshold=alpha_threshold,
            word_threshold=word_threshold,
        )

    def _run_model(
        self,
        model: ONNXSignModel,
        landmarks,
        handedness,
        allowed: set[str] | None = None,
    ) -> tuple[str | None, float]:
        try:
            feats = build_features(
                landmarks,
                handedness,
                feature_set=model.feature_set,
                distances=model.distances,
            )
        except (NoHandError, ValueError):
            return None, 0.0
        return model.predict(feats, allowed_labels=allowed)

    def _alpha_type(self, label: str) -> PredType:
        return "number" if label.isdigit() else "letter"

    def predict(
        self,
        landmarks,
        handedness,
        mode: Mode = "auto",
        alpha_threshold: float | None = None,
        word_threshold: float | None = None,
    ) -> Prediction | None:
        a_thr = self.alpha_threshold if alpha_threshold is None else alpha_threshold
        w_thr = self.word_threshold if word_threshold is None else word_threshold

        if mode == "letters":
            lbl, conf = self._run_model(
                self.alpha_model, landmarks, handedness, self._letter_labels
            )
            return Prediction(lbl, conf, "letter") if lbl and conf >= a_thr else None

        if mode == "numbers":
            lbl, conf = self._run_model(
                self.alpha_model, landmarks, handedness, self._number_labels
            )
            return Prediction(lbl, conf, "number") if lbl and conf >= a_thr else None

        if mode == "alphanumeric":
            lbl, conf = self._run_model(self.alpha_model, landmarks, handedness)
            return (
                Prediction(lbl, conf, self._alpha_type(lbl))
                if lbl and conf >= a_thr
                else None
            )

        if mode == "words":
            lbl, conf = self._run_model(self.word_model, landmarks, handedness)
            return Prediction(lbl, conf, "word") if lbl and conf >= w_thr else None

        if mode == "auto":
            a_lbl, a_conf = self._run_model(self.alpha_model, landmarks, handedness)
            w_lbl, w_conf = self._run_model(self.word_model, landmarks, handedness)

            a_ok = a_lbl is not None and a_conf >= a_thr
            w_ok = w_lbl is not None and w_conf >= w_thr

            if w_ok and a_ok:
                # Words win on ties
                if w_conf >= a_conf:
                    return Prediction(w_lbl, w_conf, "word")
                return Prediction(a_lbl, a_conf, self._alpha_type(a_lbl))
            if w_ok:
                return Prediction(w_lbl, w_conf, "word")
            if a_ok:
                return Prediction(a_lbl, a_conf, self._alpha_type(a_lbl))
            return None

        raise ValueError(f"Unknown mode: {mode!r}")