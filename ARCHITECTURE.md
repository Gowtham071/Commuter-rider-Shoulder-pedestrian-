# System Architecture

1. **Capture Layer:** Rear-facing wide-angle camera mounted beneath the pillion grab rail (existing Android device or ESP32-S3 camera module).
2. **Detection & Tracking:** YOLO11n detects road vehicles (`car`, `motorcycle`, `bus`, `truck`) and ByteTrack assigns persistent track IDs across frames.
3. **Scale-Rate TTC Estimator:** Estimates `TTC = w / (dw/dt)` from EMA-smoothed bounding-box width `w` without camera intrinsics calibration, holding the prior estimate during pitch jolts (`|gyro_pitch| > 0.65 rad/s`).
4. **Lens Health & Alert Layer:** Computes Laplacian variance on grayscale frames; below `45.0`, switches to `DEGRADED LENS: STEADY TAIL FALLBACK`. Otherwise maps `TTC <= 2.5s` to left/right handlebar alerts and rear strobe cues.
