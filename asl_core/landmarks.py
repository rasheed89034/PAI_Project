"""Module 9: MediaPipe Tasks HandLandmarker wrapper (VIDEO mode)."""
from pathlib import Path
import numpy as np


class HandLandmarkExtractor:
    """Extracts up to 2 hands in pixel coordinates using hand_landmarker.task."""

    def __init__(
        self,
        task_path: str | Path = "models/mediapipe/hand_landmarker.task",
        num_hands: int = 2,
        min_detection_confidence: float = 0.5,
        min_tracking_confidence: float = 0.5,
    ):
        import mediapipe as mp
        from mediapipe.tasks import python as mp_python
        from mediapipe.tasks.python import vision

        self._mp = mp
        base = mp_python.BaseOptions(model_asset_path=str(task_path))
        opts = vision.HandLandmarkerOptions(
            base_options=base,
            running_mode=vision.RunningMode.VIDEO,
            num_hands=num_hands,
            min_hand_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )
        self._detector = vision.HandLandmarker.create_from_options(opts)
        self._last_ts = -1

    def extract(self, rgb_frame: np.ndarray, timestamp_ms: int) -> tuple[np.ndarray, list[str]]:
        """Return (landmarks (K, 21, 3) in pixels, handedness list) for an RGB frame."""
        if timestamp_ms <= self._last_ts:
            timestamp_ms = self._last_ts + 1
        self._last_ts = timestamp_ms

        h, w = rgb_frame.shape[:2]
        mp_img = self._mp.Image(image_format=self._mp.ImageFormat.SRGB, data=rgb_frame)
        res = self._detector.detect_for_video(mp_img, timestamp_ms)

        if not res.hand_landmarks:
            return np.zeros((0, 21, 3), dtype=np.float32), []

        hands, labels = [], []
        for lms, hd in zip(res.hand_landmarks, res.handedness):
            pts = np.array([[p.x * w, p.y * h, p.z * w] for p in lms], dtype=np.float32)
            hands.append(pts)
            labels.append(hd[0].category_name if hd else "Right")
        return np.stack(hands), labels

    def close(self):
        self._detector.close()