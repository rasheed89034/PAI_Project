"""Module 3: Normalization. Used by BOTH training and live inference. No I/O.

Input: (21, 3) landmarks in pixels of the UN-mirrored frame, plus MediaPipe's
handedness string. Output: 63 float32 values.
"""
import numpy as np

WRIST, MIDDLE_MCP = 0, 9


def normalize_hand(landmarks, handedness="Right", rotate=False):
    pts = np.array(landmarks, dtype=np.float32)  # always a copy
    if pts.shape != (21, 3):
        raise ValueError(f"expected shape (21, 3), got {pts.shape}")
    pts -= pts[WRIST].copy()                 # wrist becomes the origin
    if handedness == "Left":                 # one model serves both hands
        pts[:, 0] *= -1
    size = np.linalg.norm(pts[MIDDLE_MCP])   # wrist to middle-finger knuckle
    if size < 1e-6:
        raise ValueError("degenerate hand: wrist and middle knuckle overlap")
    pts /= size
    # Off by default: direction matters in ASL (e.g. K vs P)
    if rotate:
        vx, vy = pts[MIDDLE_MCP, 0], pts[MIDDLE_MCP, 1]
        a = -np.arctan2(vx, -vy)             # turn the palm axis to point up
        r = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]], np.float32)
        pts[:, :2] = pts[:, :2] @ r.T
    return pts.reshape(63)