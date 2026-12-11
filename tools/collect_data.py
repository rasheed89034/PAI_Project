"""Module 13: Record custom ASL landmark samples from webcam.

Usage:
    python tools/collect_data.py --label hello --count 25 --person rasheed
Controls:
    SPACE : capture one sample
    c     : toggle continuous auto-capture (every 0.3s)
    q     : save and quit
"""
import argparse
import sys
import time
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from asl_core.landmarks import HandLandmarkExtractor  # noqa: E402


def pad_two_hands(hands: np.ndarray, labels: list[str]):
    """Pad (K, 21, 3) landmarks and labels to fixed 2-hand slots."""
    lm = np.zeros((2, 21, 3), dtype=np.float32)
    hd = ["", ""]
    k = min(len(hands), 2)
    for i in range(k):
        lm[i] = hands[i]
        hd[i] = labels[i] if i < len(labels) else "Right"
    return lm, hd, k


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True, help="Class name (e.g. hello, fine, love)")
    ap.add_argument("--count", type=int, default=25, help="Target number of samples")
    ap.add_argument("--person", default="user1", help="Group/person ID for leak-free splits")
    ap.add_argument("--camera", type=int, default=0)
    ap.add_argument("--out", default=str(ROOT / "data" / "phone_samples"))
    args = ap.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{args.label}_{args.person}_{int(time.time())}.npz"

    extractor = HandLandmarkExtractor(ROOT / "models" / "mediapipe" / "hand_landmarker.task")
    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        raise SystemExit(f"Could not open camera {args.camera}")

    saved_lm, saved_hd, saved_nh = [], [], []
    auto_mode = False
    last_cap = 0.0

    print(f"Recording '{args.label}' ({args.count} samples). SPACE=capture, c=auto, q=quit")

    try:
        while len(saved_lm) < args.count:
            ok, frame = cap.read()
            if not ok:
                break

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            ts_ms = int(time.monotonic() * 1000)
            hands, hd_labels = extractor.extract(rgb, ts_ms)

            # Draw landmarks on preview
            vis = frame.copy()
            for hand in hands:
                for x, y, _ in hand:
                    cv2.circle(vis, (int(x), int(y)), 4, (0, 0, 255), -1)

            status = f"{args.label}: {len(saved_lm)}/{args.count} | hands={len(hands)} | auto={'ON' if auto_mode else 'OFF'}"
            cv2.putText(vis, status, (15, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 255, 0), 2)
            cv2.imshow("ASL Data Collector", vis)

            key = cv2.waitKey(1) & 0xFF
            now = time.monotonic()
            capture_now = (key == ord(" ")) or (auto_mode and (now - last_cap >= 0.3))

            if capture_now and len(hands) > 0:
                lm2, hd2, k = pad_two_hands(hands, hd_labels)
                saved_lm.append(lm2)
                saved_hd.append(hd2)
                saved_nh.append(k)
                last_cap = now
                print(f"  captured {len(saved_lm)}/{args.count} ({k} hand(s))")
            elif key == ord("c"):
                auto_mode = not auto_mode
            elif key == ord("q"):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()
        extractor.close()

    if not saved_lm:
        print("No samples captured.")
        return

    n = len(saved_lm)
    np.savez(
        out_path,
        landmarks=np.stack(saved_lm).astype(np.float32),
        handedness=np.array(saved_hd),
        n_hands=np.array(saved_nh, dtype=np.int64),
        labels=np.array([args.label] * n),
        groups=np.array([args.person] * n),
    )
    print(f"Saved {n} samples to {out_path}")


if __name__ == "__main__":
    main()