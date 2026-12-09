# FORM! Push-Up Counter

FORM! is a browser-based computer vision tool that counts push-ups, provides real-time movement feedback, and records repetition-level data. All pose inference runs on the user's device using a webcam and MediaPipe. No account, installation, wearable sensor, or paid inference API is required.

**[Launch FORM!](https://aaron-ragsdale.github.io/pushup-counter/)**

## Features

- Automatic repetition counting with clean and flagged rep totals.
- Three camera views with 2D or estimated 3D pose analysis.
- Automatic ground-line calibration and a three-second countdown.
- Live elbow angle, movement phase, pose skeleton, and tracking FPS.
- Adjustable depth target (70–135°, default 100°).
- Form feedback for shallow depth, possible knee contact, and hip alignment, depending on camera view.
- Automatic pause and recalibration when tracking is lost or the camera or hands move substantially.
- Per-repetition CSV export for reviewing and comparing sets.
- Lightweight and full pose models with GPU and CPU inference options.

## Getting started

1. Place your camera on a stable surface near floor height, with enough space to perform push-ups safely.
2. Select the camera view, performance mode, and processor.
3. Click **Enable camera**, grant permission, and wait for the pose model to load.
4. Check that the relevant joints are visible. The yellow floor slider is a reference before calibration.
5. Click **Start counting** and hold a straight-arm plank briefly. FORM! locks the cyan ground line automatically and starts a 3-2-1 countdown.
6. Lower your body and return to the top position. Watch the rep count and feedback update.
7. Click **Stop** to finish and **Download CSV** to save your results. **Reset counts** clears both the totals and the recorded rep history.

## Camera views

| View | Tracking approach | Form feedback |
| --- | --- | --- |
| Diagonal (3D) | Estimated 3D world landmarks when available | Depth, possible knee contact, hip alignment |
| Side-on (2D) | Image-space landmarks with aspect-ratio correction | Depth, possible knee contact, hip alignment |
| Straight-on (Front) | Estimated 3D elbow angles when available, with shoulder-drop cues | Depth only |

For diagonal and side-on views, keep shoulders, elbows, wrists, hips, knees, and feet visible. Straight-on mode is intended for upper-body repetition tracking when the lower body is harder to see.

## How repetition counting works

FORM! uses MediaPipe Pose Landmarker to estimate body landmarks. It smooths landmark positions and calculates elbow angles from the shoulder, elbow, and wrist. During calibration it establishes a personalized top-position elbow angle, shoulder height relative to the wrists, and hand and foot reference positions.

A state machine tracks the transition from the top position through the lowering phase and back to the top. Minimum movement and timing requirements help reject small motions and duplicate counts. Front-facing tracking also uses relative shoulder drop to help detect repetitions.

The configurable depth target determines whether a completed repetition is flagged as shallow; it is not the sole threshold for counting a repetition. A sufficiently large down-and-up movement can count even if it misses the selected depth target.

### Form flags

- **Shallow depth:** The minimum estimated elbow angle exceeds the selected depth target.
- **Knees down:** Knee landmarks suggest possible contact with the calibrated ground line.
- **Hips sagging / hips piked:** Sustained deviation from the estimated shoulder-to-ankle alignment.

A completed repetition with any applicable flag is counted as flagged; otherwise it is counted as clean. Putting your knees down does not itself pause a calibrated set. Knee and hip checks are not applied in front-facing mode.

If the camera shifts, hands move substantially, or pose tracking is lost for a sustained period, counting pauses. Select **Recalibrate & resume** to establish a new baseline without losing completed repetitions.

## Data export

The **Download CSV** button exports one row per completed repetition, plus a summary of clean, flagged, and total reps.

| Field | Description |
| --- | --- |
| Rep | Sequential repetition number |
| Time | Local time when the repetition was recorded |
| View | Selected camera mode |
| Result | Clean or Flagged |
| Flags | Reasons for flagging, if any |
| Min Elbow Angle (deg) | Estimated minimum elbow angle during the rep |
| Depth Target (deg) | Selected depth threshold |
| Shoulder Drop (%) | Maximum estimated shoulder drop relative to the calibrated baseline |

The exported data can support personal practice, movement-data exploration, and comparisons across sets. Session records are held in memory, so download the CSV before refreshing or closing the page.

## Performance and troubleshooting

- **Smooth (iPad):** Uses the MediaPipe Lite model and a lower inference frequency.
- **Standard (Mac):** Uses the Full model and a higher inference frequency.
- **GPU / CPU:** Select before enabling the camera. The app automatically attempts CPU inference if GPU initialization fails.
- **Camera access:** Use HTTPS or localhost and grant browser camera permission.
- **Unstable tracking:** Improve lighting, keep the camera steady, and ensure the relevant joints remain visible.
- **Missed repetitions:** Begin with extended arms, make a clear lowering movement, and return to the top position.
- **Unexpected flags:** Check camera perspective and recalibrate the ground baseline. Try a different camera view if needed.

Full-screen mode and the optional skeleton overlay are available in the camera interface. Actual tracking performance varies by device and browser.

## Run locally

The application is a standalone HTML file with embedded CSS and JavaScript. No build step is required.

```bash
git clone https://github.com/aaron-ragsdale/pushup-counter.git
cd pushup-counter
python3 -m http.server 8000
```

Open http://localhost:8000 in a compatible browser and allow camera access. An internet connection is required to retrieve the external MediaPipe runtime and pretrained model files when they are not already cached.

## Technology and privacy

- HTML, CSS, and JavaScript
- MediaPipe Tasks Vision Pose Landmarker (0.10.21)
- Lite and Full pretrained pose models
- WebAssembly runtime with GPU/CPU delegate options
- Canvas-based camera visualization
- Browser-generated CSV files

Camera frames and pose inference stay in the browser. The application does not implement video upload, server-side inference, or account-based session storage. External model and runtime downloads are required.

## Limitations

FORM! is an experimental movement-tracking tool, not a validated exercise or clinical assessment. Single-camera pose estimates are affected by lighting, occlusion, camera placement, and model accuracy. Estimated 3D landmarks are not direct depth measurements, and the calibrated floor line is an image-based reference rather than a physical contact sensor. A clean rep means no implemented flag was triggered, not that every aspect of exercise form was verified.
