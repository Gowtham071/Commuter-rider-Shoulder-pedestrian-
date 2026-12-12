import argparse
import math
import cv2
from ultralytics import YOLO
from src.config_loader import load_config
from src.detector import VEHICLE_CLASSES
from src.ttc_estimator import ScaleRateTTCEstimator
from src.alert_engine import evaluate_zone, is_lens_degraded


def run(video_path: str, output_path: str, config_path: str = "config.yaml", weights: str | None = None) -> None:
    cfg = load_config(config_path)
    model = YOLO(weights or cfg["weights"])
    estimator = ScaleRateTTCEstimator(
        alpha=float(cfg["ema_alpha"]),
        min_growth_px_s=float(cfg["min_growth_px_s"]),
        pitch_limit=float(cfg["gyro_pitch_limit_rad_s"]),
    )
    ttc_warn_s = float(cfg["ttc_warn_s"])
    conf_threshold = float(cfg["conf_threshold"])
    min_sharpness = float(cfg["min_sharpness_laplacian"])

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    writer = cv2.VideoWriter(output_path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))

    frame_idx = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        timestamp_s = frame_idx / fps
        frame_idx += 1

        degraded = is_lens_degraded(frame, min_sharpness=min_sharpness)
        results = model.track(frame, persist=True, classes=VEHICLE_CLASSES, conf=conf_threshold, verbose=False)
        left_alert = right_alert = False

        if results and results[0].boxes is not None and results[0].boxes.id is not None:
            boxes = results[0].boxes.xyxy.cpu().numpy()
            ids = results[0].boxes.id.int().cpu().tolist()
            for (x1, y1, x2, y2), track_id in zip(boxes, ids):
                box_w = float(x2 - x1)
                cx = 0.5 * (x1 + x2)
                ttc = math.inf if degraded else estimator.update(track_id, box_w, timestamp_s)

                is_risk = ttc <= ttc_warn_s
                if is_risk:
                    if evaluate_zone(cx, width) == "left":
                        left_alert = True
                    else:
                        right_alert = True

                color = (0, 0, 255) if is_risk else (0, 200, 120)
                cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), color, 2)
                label = f"ID {track_id}" if ttc == math.inf else f"ID {track_id} | TTC {ttc:.1f}s"
                cv2.putText(frame, label, (int(x1), max(20, int(y1) - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 2)

        status = "DEGRADED LENS: STEADY TAIL FALLBACK" if degraded else f"L:{int(left_alert)}  R:{int(right_alert)}"
        cv2.putText(frame, status, (20, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.85, (0, 215, 255), 2)
        writer.write(frame)

    cap.release()
    writer.release()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", required=True)
    parser.add_argument("--out", default="demo_output.mp4")
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--weights", default=None)
    args = parser.parse_args()
    run(args.video, args.out, config_path=args.config, weights=args.weights)
