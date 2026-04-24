# Spacetime Simulator v6.0

A professional-grade general relativity physics simulator with real NASA exoplanet data integration, a six-tool diagnostic suite, and a one-click GUI.

## Why it exists

Built to make gravitational physics tangible — orbital mechanics, spacetime curvature, and GR time dilation are difficult to visualise from equations alone. This simulator lets you load real planetary systems and watch the physics unfold with publication-quality output.

## What it does

- **GR physics engine** — Schwarzschild metric, time dilation, post-Newtonian gravity, Mercury precession
- **Real NASA data** — TRAPPIST-1 (7 planets), Kepler-90 (8 planets), Solar System via NASA Exoplanet Archive
- **Six diagnostic tools** — stability monitor, curvature probes, geodesic tracker, FFT wave analyser, time-dilation clocks, 3D field visualiser
- **Data export** — CSV (per-frame metrics), JSON (metadata), PNG (6-panel analysis plots), MP4 (3D animations)
- **GUI v6.0** — 12 one-click operations, config-based scenarios, batch runner, results viewer

Energy conservation accuracy: **0.004–0.014% drift** over 400–600 frames.

## Requirements

```bash
pip install numpy scipy matplotlib astropy requests
# For GUI:
pip install tk
# For MP4 export:
pip install ffmpeg-python  # or install ffmpeg system-wide
```

## Usage

```bash
# Launch GUI
python3 spacetime_gui.py

# Command line — run TRAPPIST-1 real system
PYTHONPATH=. python3 run_from_config.py configs/real_trappist-1.json

# Full physics analysis
PYTHONPATH=. python3 run_ultimate.py 200

# Generate 3D animation
PYTHONPATH=. python3 run_with_animation.py 100

# Validate GR calculations
PYTHONPATH=. python3 test_gr_physics.py
```

## GR validation checks

| Test | Result |
|------|--------|
| Earth Schwarzschild radius | 8.87 mm ✓ |
| GPS time dilation | 0.477 ns/s ✓ |
| Mercury precession (partial) | 2.49 arcsec/century ✓ |

## License

MIT © 2026 s33ker35
