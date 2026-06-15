# FactorySight AI

## Overview
A real-time webcam computer vision classifier for automotive manufacturing quality inspection.

FactorySight AI simulates a factory inspection station where a camera watches parts moving through a workcell and classifies each inspection as `PASS`, `FAIL`, or `REVIEW`.

## Why This Project
This project is built to simulate factory-of-the-future quality enforcement using edge computer vision. It maps directly to camera hardware interfacing, OpenCV pipelines, measurements, motion-ready inspection loops, defect detection, SQLite logging, and dashboard KPIs.

## Features
- Real-time webcam inspection
- PASS/FAIL/REVIEW classification
- OpenCV contour detection
- Measurement validation
- Hole detection
- Scratch detection
- Rotation detection
- SQLite inspection logging
- KPI dashboard
- Tolerance configuration
- Synthetic sample image generator for no-hardware demos

## Tech Stack
Python, OpenCV, FastAPI, React, TypeScript, TailwindCSS, SQLite, Linux

## Computer Vision Pipeline
The backend captures a webcam frame or accepts an uploaded image, then runs a modular rule-based inspection pipeline:

1. Convert the frame to grayscale.
2. Apply Gaussian blur to reduce camera noise.
3. Apply adaptive thresholding to segment the part from the background.
4. Use morphological close/open operations to stabilize the part mask.
5. Find external contours and select valid part candidates.
6. Detect multiple candidates as a `REVIEW` condition.
7. Use the largest valid contour as the inspected part.
8. Estimate the minimum-area rotated rectangle and draw its bounding box.
9. Calculate centroid, pixel width, pixel height, and rotation angle.
10. Convert width and height to millimeters with the configurable `pixel_to_mm` ratio.
11. Detect holes by finding bright circular regions inside the part ROI.
12. Detect major scratches using dark-pixel masking plus probabilistic Hough lines.
13. Classify the result:
    - `PASS` when dimensions, holes, rotation, and defects are within tolerance.
    - `FAIL` when a measurable quality rule is violated.
    - `REVIEW` when detection is uncertain, noisy, missing, partial, or ambiguous.
14. Store the inspection and snapshot path in SQLite.

The classifier is intentionally rule-based first, but the `backend/app/vision/` modules leave clear extension points for YOLO, PyTorch, multi-camera tracking, or PLC-triggered inspection.

## Setup Instructions

### Backend
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API runs at `http://localhost:8000`.

### Frontend
```bash
cd frontend
npm install
npm run dev
```

The dashboard runs at `http://localhost:5173`.

## Demo Instructions

### Run The Webcam Classifier
1. Start the backend.
2. Start the frontend.
3. Open `http://localhost:5173`.
4. Go to **Live Inspection**.
5. Click **Start** to open the default webcam.
6. Hold a simple part-like object against a light background.
7. Watch the processed frame draw the part box, centroid, measurements, status, and defects.
8. Click **Log** only when you want to store a specific inspection result in SQLite.

### Generate And Inspect Sample Images
```bash
cd backend
python app/sample_data/generate_samples.py
uvicorn app.main:app --reload
```

In the frontend, go to **Live Inspection**, click **Inspect sample image**, and upload one of:

- `backend/app/sample_data/good_part.png`
- `backend/app/sample_data/missing_hole.png`
- `backend/app/sample_data/scratched_part.png`
- `backend/app/sample_data/oversized_part.png`
- `backend/app/sample_data/undersized_part.png`
- `backend/app/sample_data/rotated_part.png`

Each upload is classified and logged to SQLite, so the Dashboard and History pages update with real inspection records.

## API Endpoints
- `GET /health`
- `GET /webcam/start`
- `GET /webcam/stop`
- `GET /webcam/frame`
- `POST /inspect/image`
- `GET /inspections`
- `GET /inspections/{id}`
- `GET /kpis`
- `GET /config/tolerances`
- `POST /config/tolerances`

## Default Tolerances
```json
{
  "expected_width_mm": 85.0,
  "expected_height_mm": 45.0,
  "width_tolerance_mm": 3.0,
  "height_tolerance_mm": 3.0,
  "required_hole_count": 2,
  "max_rotation_deg": 8.0,
  "pixel_to_mm": 0.5
}
```

## Optional Docker Support
This app is Linux-compatible and can be containerized. For real webcam access, run the backend container with access to the host video device, for example `/dev/video0`, and map port `8000`.

## Future Improvements
- YOLO defect detection model
- Nvidia Jetson deployment
- Raspberry Pi camera support
- PLC integration
- Multi-camera inspection
- Real conveyor belt trigger
