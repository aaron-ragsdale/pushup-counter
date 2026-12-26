# Push-up model comparison v1

In Testing mode with Diagonal (3D) selected, the counter sends five derived numbers per valid frame to the OpenSportSense worker. This runs on the device. No video, pose data or labels are sent to a server. The vendored module is the exact src/motion.mjs from aaron-ragsdale/OpenSportSense-SDK commit 66265ca3ec283c0bbf74769d7172897886a12445.

The worker samples a rolling 24-point window at 50 ms spacing. It evaluates every 150 ms and on a completed rep. Only event predictions appear in the UI and CSV. A gap over 200 ms clears the buffer. A rep with too little history, or one finalized manually after the last frame, may have no prediction. Raw Min Elbow uses the incoming pose, Filtered Pose Min Elbow uses smoothed landmarks, and Min Elbow Angle includes the extra angle filter. Raw estimates are not measured ground truth.

## Limits

This is a shadow comparison. Only the existing counter determines boundaries, counts and flags. Both models must choose Full, Shallow or Knee-supported whenever the window is available. These are approximate movement classes, not judgments of correctness. Ignore predictions for other variations. No idle, repositioning, mixed-form or incomplete-extension class was trained. A rep missed by the counter has no event prediction. Scores are uncalibrated.

## Reproduce

From the pushup-counter root, use Node 22+ and Python with NumPy and scikit-learn (tested with scikit-learn 1.8). Keep the recording and intermediate windows private, outside the repository.

```sh
node training/extract.mjs /path/to/motion-lab-consolidated-all.csv > /tmp/windows.json
python training/train.py /tmp/windows.json /tmp/pushup.json
```

The extractor replays the app's own inline analysis functions in Node with a DOM stub. It skips the countdown, assumes 640 × 480, and expects the original numeric MotionLab schema with simple unquoted metadata fields. A changed app can alter segmentation. The ten diagonal recordings are from one participant. Clip labels are provisional recollections applied to the whole clip. Trials 1–3 are full, 4–6 shallow, 7–10 knee-supported. The exact variation of trial 10 is uncertain. No side clips were trained on.

Each clip is sampled at every second, third and fourth frame. The 107 overlapping windows (30 full, 39 shallow, 38 knee-supported) are repeated observations, not 107 independent trials. The forest and TCN each matched the provisional labels on 107/107 windows when each clip and all its replays were held out together. Production weights were then fit on all clips. Both learners could be using setup differences. There is no independent validation of counting, anatomy, other participants, camera positions or speeds. Compare on new labeled sessions before using a prediction to influence scoring.
