"""Module 17: End-to-end integration test replaying a recorded landmark stream."""
from pathlib import Path
import numpy as np

from asl_core.router import SignRouter
from asl_core.stabilizer import PredictionStabilizer
from asl_core.word_builder import WordBuilder

ROOT = Path(__file__).resolve().parents[1]


def _pick_confident_sample(router: SignRouter, npz_path: Path, mode: str, target_label: str):
    """Find a real sample from the dataset that the ONNX model classifies as target_label."""
    d = np.load(npz_path, allow_pickle=True)
    for lm, hd, lbl in zip(d["landmarks"], d["handedness"], d["labels"]):
        if str(lbl) == target_label:
            pred = router.predict(lm, hd, mode=mode)
            if pred is not None and pred.label == target_label:
                return lm, hd
    raise AssertionError(f"No confident sample found for {target_label!r} in {npz_path.name}")


def test_replay_stream_forms_hybrid_text():
    router = SignRouter.from_dir(ROOT / "models", alpha_threshold=0.5, word_threshold=0.5)
    stabilizer = PredictionStabilizer(window_size=3, hold_time=0.5, cooldown_time=0.5)
    builder = WordBuilder(word_pause_time=1.5)

    h_lm, h_hd = _pick_confident_sample(router, ROOT / "data/landmarks/alphanumeric.npz", "letters", "h")
    i_lm, i_hd = _pick_confident_sample(router, ROOT / "data/landmarks/alphanumeric.npz", "letters", "i")
    w_lm, w_hd = _pick_confident_sample(router, ROOT / "data/landmarks/words.npz", "words", "your")

    # Build a synthetic timeline at 10 fps (0.1s per frame):
    # Hold "h" (1.0s) -> hand removed (0.4s) -> hold "i" (1.0s) -> hand removed (0.4s) -> hold "your" (1.0s)
    stream = (
        [("letters", h_lm, h_hd)] * 10
        + [("letters", None, None)] * 4
        + [("letters", i_lm, i_hd)] * 10
        + [("words", None, None)] * 4
        + [("words", w_lm, w_hd)] * 10
    )

    t = 0.0
    for mode, lm, hd in stream:
        hand_present = lm is not None
        pred = router.predict(lm, hd, mode=mode) if hand_present else None
        res = stabilizer.update(pred, now=t)
        if res.committed is not None:
            builder.commit(res.committed, now=t)
        else:
            builder.tick(hand_present=hand_present, now=t)
        t += 0.1

    assert builder.text == "HI YOUR"