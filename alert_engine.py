import cv2


def is_lens_degraded(frame, min_sharpness: float = 45.0) -> bool:
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return float(cv2.Laplacian(gray, cv2.CV_64F).var()) < min_sharpness


def evaluate_zone(center_x: float, frame_width: int) -> str:
    return "left" if center_x < frame_width * 0.5 else "right"
