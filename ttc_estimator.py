from dataclasses import dataclass
import math


@dataclass
class TrackState:
    width_px: float
    timestamp_s: float
    ttc_s: float = math.inf


class ScaleRateTTCEstimator:
    """Estimates Time-to-Collision from bounding-box width growth rate: TTC = w / (dw/dt)."""

    def __init__(self, alpha: float = 0.35, min_growth_px_s: float = 8.0, pitch_limit: float = 0.65) -> None:
        self.alpha = alpha
        self.min_growth_px_s = min_growth_px_s
        self.pitch_limit = pitch_limit
        self._tracks: dict[int, TrackState] = {}

    def update(self, track_id: int, width_px: float, timestamp_s: float, gyro_pitch_rad_s: float = 0.0) -> float:
        if abs(gyro_pitch_rad_s) > self.pitch_limit:
            prev = self._tracks.get(track_id)
            return prev.ttc_s if prev else math.inf

        prev = self._tracks.get(track_id)
        if prev is None:
            self._tracks[track_id] = TrackState(width_px=width_px, timestamp_s=timestamp_s)
            return math.inf

        dt = timestamp_s - prev.timestamp_s
        if dt <= 1e-3:
            return prev.ttc_s

        smoothed_w = self.alpha * width_px + (1.0 - self.alpha) * prev.width_px
        dw_dt = (smoothed_w - prev.width_px) / dt

        if dw_dt <= self.min_growth_px_s:
            ttc = math.inf
        else:
            ttc = max(0.1, min(15.0, smoothed_w / dw_dt))

        self._tracks[track_id] = TrackState(width_px=smoothed_w, timestamp_s=timestamp_s, ttc_s=ttc)
        return ttc
