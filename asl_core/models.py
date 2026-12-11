"""Module 9: ONNX Runtime model loader for alphanumeric and word classifiers."""
import json
from pathlib import Path
import numpy as np
import onnxruntime as ort


def softmax(logits: np.ndarray) -> np.ndarray:
    z = logits - np.max(logits, axis=-1, keepdims=True)
    e = np.exp(z)
    return e / np.sum(e, axis=-1, keepdims=True)


class ONNXSignModel:
    """Wraps a single exported ONNX classifier (alphanumeric or words)."""

    def __init__(self, model_dir: str | Path):
        self.model_dir = Path(model_dir)
        self.meta = json.loads((self.model_dir / "meta.json").read_text())
        self.labels: list[str] = json.loads((self.model_dir / "labels.json").read_text())
        self.feature_set: str = self.meta["feature_set"]
        self.distances: bool = bool(self.meta.get("distances", False))
        self.n_features: int = int(self.meta["n_features"])

        self.session = ort.InferenceSession(
            str(self.model_dir / "model.onnx"),
            providers=["CPUExecutionProvider"],
        )
        self.input_name = self.session.get_inputs()[0].name

    def predict_proba(self, features: np.ndarray) -> np.ndarray:
        x = np.asarray(features, dtype=np.float32).reshape(1, -1)
        if x.shape[1] != self.n_features:
            raise ValueError(f"Expected {self.n_features} features, got {x.shape[1]}")
        logits = self.session.run(None, {self.input_name: x})[0]
        return softmax(logits)[0]

    def predict(
        self,
        features: np.ndarray,
        allowed_labels: set[str] | None = None,
    ) -> tuple[str | None, float]:
        """Return (best_label, confidence).

        If allowed_labels is given, probabilities are still computed over all classes
        so out-of-subset signs keep low confidence instead of being artificially boosted.
        """
        probs = self.predict_proba(features)
        if allowed_labels is None:
            idx = int(np.argmax(probs))
            return self.labels[idx], float(probs[idx])

        best_label, best_conf = None, -1.0
        for i, lbl in enumerate(self.labels):
            if lbl in allowed_labels and float(probs[i]) > best_conf:
                best_label, best_conf = lbl, float(probs[i])
        if best_label is None:
            return None, 0.0
        return best_label, best_conf