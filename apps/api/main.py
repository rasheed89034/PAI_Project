"""Module 15: FastAPI service for real-time ASL inference over WebSocket and REST."""
import sys
import time
from pathlib import Path
from typing import Literal

import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from asl_core.router import Mode, SignRouter  # noqa: E402
from asl_core.stabilizer import PredictionStabilizer  # noqa: E402
from asl_core.word_builder import WordBuilder  # noqa: E402

app = FastAPI(title="ASL Recognition API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

router = SignRouter.from_dir(ROOT / "models")


class LandmarkRequest(BaseModel):
    landmarks: list[list[list[float]]]  # shape (K, 21, 3)
    handedness: list[str] = ["Right"]
    mode: Mode = "auto"
    alpha_threshold: float | None = None
    word_threshold: float | None = None
    width: float | None = None
    height: float | None = None


def _to_pixel_array(
    landmarks: list, width: float | None = None, height: float | None = None
) -> np.ndarray:
    if not landmarks:
        return np.zeros((0, 21, 3), dtype=np.float32)
    arr = np.asarray(landmarks, dtype=np.float32).reshape(-1, 21, 3)
    if width and height:
        arr[..., 0] *= float(width)
        arr[..., 1] *= float(height)
        arr[..., 2] *= float(width)
    return arr


@app.get("/health")
def health():
    return {
        "status": "ok",
        "alphanumeric_classes": len(router.alpha_model.labels),
        "word_classes": len(router.word_model.labels),
        "words": router.word_model.labels,
    }


@app.post("/predict/landmarks")
def predict_landmarks(req: LandmarkRequest):
    lm = _to_pixel_array(req.landmarks, req.width, req.height)
    pred = router.predict(
        lm,
        req.handedness,
        mode=req.mode,
        alpha_threshold=req.alpha_threshold,
        word_threshold=req.word_threshold,
    )
    if pred is None:
        return {"label": None, "confidence": 0.0, "type": None}
    return {
        "label": pred.label,
        "confidence": round(pred.confidence, 4),
        "type": pred.pred_type,
    }


@app.websocket("/ws/predict")
async def ws_predict(ws: WebSocket):
    await ws.accept()

    mode: Mode = "auto"
    alpha_thr = router.alpha_threshold
    word_thr = router.word_threshold
    stabilizer = PredictionStabilizer(window_size=5, hold_time=0.8, cooldown_time=1.0)
    builder = WordBuilder(word_pause_time=2.0)

    def make_payload(res=None, finalized_word=None):
        return {
            "state": res.state if res else stabilizer.state,
            "label": res.candidate if res else None,
            "type": res.candidate_type if res else None,
            "confidence": round(res.confidence, 4) if res else 0.0,
            "hold_progress": round(res.hold_progress, 4) if res else 0.0,
            "committed": (
                {
                    "label": res.committed.label,
                    "type": res.committed.pred_type,
                    "confidence": round(res.committed.confidence, 4),
                }
                if (res and res.committed)
                else None
            ),
            "finalized_word": finalized_word,
            "committed_text": " ".join(builder.finalized),
            "current_buffer": builder.current,
            "full_text": builder.text,
        }

    try:
        while True:
            msg = await ws.receive_json()
            msg_type: Literal["frame", "config", "control"] = msg.get("type", "frame")

            if msg_type == "config":
                if "mode" in msg:
                    mode = msg["mode"]
                if "alpha_threshold" in msg:
                    alpha_thr = float(msg["alpha_threshold"])
                if "word_threshold" in msg:
                    word_thr = float(msg["word_threshold"])
                if "hold_time" in msg:
                    stabilizer.hold_time = float(msg["hold_time"])
                if "cooldown_time" in msg:
                    stabilizer.cooldown_time = float(msg["cooldown_time"])
                if "word_pause_time" in msg:
                    builder.word_pause_time = float(msg["word_pause_time"])
                await ws.send_json(make_payload())
                continue

            if msg_type == "control":
                action = msg.get("action")
                finalized = None
                if action == "backspace":
                    builder.backspace()
                elif action == "space":
                    finalized = builder.space()
                elif action == "clear":
                    builder.clear()
                    stabilizer.reset()
                elif action == "reset":
                    stabilizer.reset()
                await ws.send_json(make_payload(finalized_word=finalized))
                continue

            # Default: "frame"
            now = float(msg.get("timestamp") or time.monotonic())
            lm = _to_pixel_array(
                msg.get("landmarks", []),
                msg.get("width"),
                msg.get("height"),
            )
            handedness = msg.get("handedness", [])
            hand_present = len(lm) > 0

            pred = (
                router.predict(
                    lm,
                    handedness,
                    mode=mode,
                    alpha_threshold=alpha_thr,
                    word_threshold=word_thr,
                )
                if hand_present
                else None
            )

            res = stabilizer.update(pred, now=now)
            finalized_word = None
            if res.committed is not None:
                finalized_word = builder.commit(res.committed, now=now)
            else:
                finalized_word = builder.tick(hand_present=hand_present, now=now)

            await ws.send_json(make_payload(res=res, finalized_word=finalized_word))

    except WebSocketDisconnect:
        return