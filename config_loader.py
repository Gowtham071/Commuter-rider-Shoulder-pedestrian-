from pathlib import Path
import yaml

DEFAULT_CONFIG = {
    "weights": "yolo11n.pt",
    "conf_threshold": 0.35,
    "ttc_warn_s": 2.5,
    "ema_alpha": 0.35,
    "min_growth_px_s": 8.0,
    "gyro_pitch_limit_rad_s": 0.65,
    "min_sharpness_laplacian": 45.0,
}


def load_config(path: str | Path = "config.yaml") -> dict:
    cfg = dict(DEFAULT_CONFIG)
    cfg_path = Path(path)
    if cfg_path.exists():
        loaded = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}
        cfg.update(loaded)
    return cfg
