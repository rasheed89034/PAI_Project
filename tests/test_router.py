import numpy as np
import pytest

from asl_core.router import SignRouter


class FakeModel:
    def __init__(self, labels, probs, feature_set="single", distances=False):
        self.labels = labels
        self._probs = np.array(probs, dtype=np.float32)
        self.feature_set = feature_set
        self.distances = distances

    def predict(self, features, allowed_labels=None):
        if allowed_labels is None:
            i = int(np.argmax(self._probs))
            return self.labels[i], float(self._probs[i])
        best_l, best_c = None, -1.0
        for i, l in enumerate(self.labels):
            if l in allowed_labels and float(self._probs[i]) > best_c:
                best_l, best_c = l, float(self._probs[i])
        return (best_l, best_c) if best_l else (None, 0.0)


def sample_hand(seed=0):
    return (np.random.default_rng(seed).random((1, 21, 3)) * 200 + 50).astype(np.float32)


def test_letters_and_numbers_modes():
    alpha = FakeModel(["0", "5", "a", "b"], [0.05, 0.85, 0.08, 0.02])
    words = FakeModel(["love", "want"], [0.90, 0.10], feature_set="two_hand")
    router = SignRouter(alpha, words, alpha_threshold=0.7, word_threshold=0.7)

    # Number dominates -> numbers mode returns "5", letters mode returns None (0.08 < 0.7)
    num_pred = router.predict(sample_hand(), ["Right"], mode="numbers")
    assert num_pred is not None and num_pred.label == "5" and num_pred.pred_type == "number"
    assert router.predict(sample_hand(), ["Right"], mode="letters") is None


def test_auto_mode_word_priority_on_tie():
    alpha = FakeModel(["a", "b"], [0.85, 0.15])
    words = FakeModel(["love", "want"], [0.85, 0.15], feature_set="two_hand")
    router = SignRouter(alpha, words, alpha_threshold=0.7, word_threshold=0.7)

    pred = router.predict(sample_hand(), ["Right"], mode="auto")
    assert pred is not None and pred.label == "love" and pred.pred_type == "word"


def test_auto_mode_picks_higher_confidence():
    alpha = FakeModel(["a", "b"], [0.95, 0.05])
    words = FakeModel(["love", "want"], [0.80, 0.20], feature_set="two_hand")
    router = SignRouter(alpha, words, alpha_threshold=0.7, word_threshold=0.7)

    pred = router.predict(sample_hand(), ["Right"], mode="auto")
    assert pred is not None and pred.label == "a" and pred.pred_type == "letter"


def test_no_hand_returns_none():
    alpha = FakeModel(["a"], [0.99])
    words = FakeModel(["love"], [0.99], feature_set="two_hand")
    router = SignRouter(alpha, words)
    assert router.predict(np.zeros((2, 21, 3), np.float32), ["", ""], mode="auto") is None


def test_real_onnx_models_load_and_predict():
    router = SignRouter.from_dir("models", alpha_threshold=0.0, word_threshold=0.0)
    pred_a = router.predict(sample_hand(1), ["Right"], mode="alphanumeric")
    pred_w = router.predict(sample_hand(2), ["Right"], mode="words")
    assert pred_a is not None and 0.0 <= pred_a.confidence <= 1.0
    assert pred_w is not None and pred_w.pred_type == "word"