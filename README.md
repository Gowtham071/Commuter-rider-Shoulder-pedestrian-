# Kavach-2W (Complete Project Repository)

Calibration-free rear-approach and blind-spot collision warning system for Indian two-wheeler riders.

- **Challenge Theme:** Protecting Two-Wheeler Riders and Pedestrians
- **Protected Road Users:** Commuter two-wheeler riders (ages 18-45) and pedestrians walking along narrow rural and peri-urban shoulders.

## Repository Structure

```text
kavach-2w-v2/
├── README.md
├── LICENSE
├── requirements.txt
├── config.yaml
├── demo_run.py
├── src/
│   ├── __init__.py
│   ├── config_loader.py
│   ├── detector.py
│   ├── ttc_estimator.py
│   └── alert_engine.py
├── docs/
│   ├── ARCHITECTURE.md
│   └── EVALUATION_PROTOCOL.md
├── tests/
│   └── test_ttc_estimator.py
└── sample_data/
    └── README.md
```

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python demo_run.py --video sample_data/rear_clip.mp4 --out demo_output.mp4 --config config.yaml
```

Run the unit tests without needing a video file or GPU:

```bash
python -m unittest discover -s tests -v
```

## How It Works

1. `src/detector.py` filters YOLO detections to road vehicle classes (`car`, `motorcycle`, `bus`, `truck`).
2. `src/ttc_estimator.py` computes scale-rate Time-to-Collision (`TTC = w / (dw/dt)`) using EMA-smoothed bounding-box width and suppresses speed-breaker spikes when IMU pitch rate exceeds `0.65 rad/s`.
3. `src/alert_engine.py` maps risk (`TTC <= 2.5s`) to left/right handlebar alert zones and checks frame sharpness (Laplacian variance) to trigger a steady tail-lamp fallback when rain spray blurs the lens.

## Honest Limitations

- Heavy monsoon spray or mud on the rear lens lowers detector recall; the blur gate switches output to `DEGRADED LENS: STEADY TAIL FALLBACK`.
- Unlit vehicles at night where only headlight glare is visible can delay bounding-box width stabilization.
- Severe pothole vibration on broken rural roads requires IMU pitch gating and a damped grab-rail mount.

## Credits & Attributions

- Ultralytics YOLO (`yolo11n.pt`) for object detection and ByteTrack multi-object tracking.
- OpenCV, NumPy, and PyYAML for video I/O, sharpness checks, config loading, and overlay rendering.
- Indian Driving Dataset (IDD) referenced for mixed Indian traffic class planning.
