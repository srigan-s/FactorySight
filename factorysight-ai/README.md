# Martinrea FactorySight QA

## Overview
A real-time webcam computer vision QA system for factory inspection demos.

Martinrea FactorySight QA simulates a factory workcell where a camera inspects incoming parts and classifies each scan as `PASS`, `FAIL`, or `REVIEW`. The interview demo uses fast, explainable OpenCV rules for part presence, size, position, shape profile, and material color cue.

## Why This Project
This project is built to simulate factory-of-the-future quality enforcement using edge computer vision. It maps directly to camera hardware interfacing, OpenCV pipelines, measurements, motion-ready inspection loops, SQLite logging, and dashboard KPIs.

## Features
- Fast webcam inspection
- PASS/FAIL/REVIEW classification
- Factory part shape and material-cue identification
- OpenCV contour detection
- Size and center validation
- SQLite inspection logging
- KPI dashboard
- Tolerance configuration
- Synthetic sample image generator for no-hardware demos

## Tech Stack
Python, OpenCV, FastAPI, React, TypeScript, TailwindCSS, SQLite, Linux

## Computer Vision Pipeline
The backend captures a webcam frame or accepts an uploaded image, then runs a fast rule-based inspection pipeline:

1. Resize the frame for faster processing.
2. Convert the frame to grayscale and HSV color space.
3. Build a foreground mask from saturated or dark pixels on a plain light background.
4. Clean the mask with simple morphological open/close operations.
5. Find external contours and reject tiny noise.
6. Detect multiple workpieces as a `REVIEW` condition.
7. Use the largest valid contour as the inspected part.
8. Estimate the bounding box, center point, fill ratio, and angle.
9. Classify the part profile as round, rectangular, long, or irregular.
10. Classify the dominant material/color cue.
11. Classify the result:
    - `PASS` when one clear part is visible and inspectable.
    - `FAIL` when the part is undersized/too far or oversized/too close.
    - `REVIEW` when no part, multiple parts, or a partial part is detected.
12. Store the inspection and snapshot path in SQLite.

The classifier is intentionally rule-based first, but the `backend/app/vision/` modules leave clear extension points for YOLO, PyTorch, multi-camera tracking, or PLC-triggered inspection.

## Setup Instructions

### Backend
```bash
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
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

## How The Libraries Are Used
- **FastAPI** exposes the backend API: webcam start/stop, live frame inspection, image upload inspection, inspection history, KPIs, and configuration.
- **Uvicorn** runs the FastAPI app as the local development server on port `8000`.
- **OpenCV (`cv2`)** handles the computer vision: webcam capture, color-space conversion, threshold masks, morphology, contours, bounding boxes, annotations, and JPEG encoding.
- **NumPy** stores image frames as arrays and supports fast pixel-mask math.
- **Pydantic** defines typed request/response models for inspections, measurements, KPIs, and tolerance config.
- **SQLite** stores inspection records locally so the dashboard can show history, pass/reject counts, cycle time, and common checks.
- **React + TypeScript** builds the dashboard UI with typed components for live inspection, history, KPIs, and settings.
- **Vite** runs the frontend development server on port `5173`.
- **TailwindCSS** provides utility classes for the layout and styling.
- **Lucide React** provides the UI icons.

## Interview Explanation
You can describe the system like this:

> This is a lightweight factory QA vision station. The backend grabs a webcam frame, uses OpenCV to segment the part from a light inspection background, extracts contours, measures the part bounding box and center point, identifies a simple shape/color profile, then applies rule-based QA logic. If one part is cleanly detected in the right size range, it passes. If the part is too small or too large, it fails. If the camera sees no part, multiple parts, or a partial part, it goes to manual review. Results are logged in SQLite and shown in a React dashboard.

Why rule-based first:
- It is explainable, fast, and reliable for a controlled factory fixture.
- It does not require collecting a labeled training dataset.
- It leaves a clear upgrade path to YOLO/PyTorch if the inspection needs more complex defect detection later.

### Run The Factory QA Demo
1. Start the backend.
2. Start the frontend.
3. Open `http://localhost:5173`.
4. Go to **Live Inspection**.
5. Click **Start** to open the default webcam.
6. Put one simple part-like item on a plain light background: washer/spacer, small bracket, rectangular housing, colored cap, or 3D-printed/sample piece.
7. Watch the processed frame draw the part box, center, shape profile, material color cue, and status.
8. Click **Save** only when you want to store a specific inspection result in SQLite.

Demo talking points:
- `PASS`: one clear workpiece is centered and large enough to inspect.
- `FAIL`: the part is undersized/too far away or oversized/too close to the camera.
- `REVIEW`: no part, multiple parts, or a part partly outside the frame.

### Generate And Inspect Sample Images
```bash
cd backend
python app/sample_data/generate_samples.py
uvicorn app.main:app --reload
```

In the frontend, go to **Live Inspection**, click **Inspect sample image**, and upload one of:

- `backend/app/sample_data/good_part.png` - good round spacer
- `backend/app/sample_data/missing_hole.png` - good rectangular housing
- `backend/app/sample_data/scratched_part.png` - colored part variant
- `backend/app/sample_data/oversized_part.png` - oversized / too close
- `backend/app/sample_data/undersized_part.png` - undersized / too far
- `backend/app/sample_data/rotated_part.png` - mixed-bin review condition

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
The simplified demo only uses `pixel_to_mm` as a display scale. The other fields remain for API compatibility.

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
