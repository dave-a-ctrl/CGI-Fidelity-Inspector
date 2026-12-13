# CGI Fidelity Inspector

How much of a product survives a generative edit? This Python tool compares a reference render with an edited frame and a white-on-black paint mask.

![Synthetic panel before and after a nine-pixel shift, with amplified differences and edge overlay](comparison.png)

**Top** · Reference and candidate. **Bottom** · Absolute difference amplified 4× and edge overlay. Red marks reference edges, green marks candidate edges, and yellow indicates overlap.

## Reproduce the experiment

~~~sh
python -m pip install -r requirements.txt
python demo.py
python inspect_cgi.py reference.png candidate.png mask.png review.png > metrics.json
~~~

The synthetic panel moves nine pixels right and changes paint color. The demo checks the recovered translation against that known offset and verifies an identical-image control. Running it regenerates the four bundled PNGs.

## Reading the report

| Signal | Interpretation |
|---|---|
| dx_px, dy_px | Estimated displacement in the padded mask rectangle. Positive means right or down. |
| phase_response | Correlation peak strength. Inspect ambiguous or repetitive textures manually. |
| edge_p95_px | 95th percentile of bidirectional nearest-edge distances near the mask. |
| ssim | Grayscale structural similarity in the padded rectangle. Identical crops score 1. |
| median_delta_e00 | Median CIEDE2000 difference inside the eroded mask, excluding dark and bright reference pixels. |

Use equal-size 8-bit sRGB frames and a grayscale mask. Keep framing and exposure fixed. A shift can inflate color error because comparisons use the original pixel positions. A high score can still hide a changed badge. Inspect small features separately.

Adapted from my automotive render QA workflow. This public subset runs on the CPU and uses synthetic data. Developed with AI assistance.
