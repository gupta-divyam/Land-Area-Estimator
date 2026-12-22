# Land Area Estimator

A Python desktop tool for drawing a land boundary from coordinates and calculating its area and perimeter.

## Features
- Add coordinates in metres or place points on the canvas.
- Drag, edit and remove boundary points.
- Calculate area, perimeter and individual edge lengths.
- Detect duplicate points and intersecting boundaries.
- Save and reopen surveys as JSON.

## Run
Python 3.8+ with Tkinter is required.
```bash
python3 main.py
```

## Files
- main.py: desktop interface
- drawing_canvas.py: interactive drawing
- geometry.py: boundary validation and calculations
- storage.py: survey files
- test_survey.py: tests

Run tests with `python3 -m unittest test_survey`. This is a planar geometry tool, not a certified land surveying instrument.