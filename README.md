# CGI Fidelity Inspector

[![Image checks](https://github.com/dave-a-ctrl/CGI-Fidelity-Inspector/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/dave-a-ctrl/CGI-Fidelity-Inspector/actions/workflows/checks.yml)

![A nine-pixel shift measured at 8.97 px, with a paint color change](media/demo.gif)

[Video · 6 seconds](media/demo.mp4) · [Still image](media/cover.png) · [Portfolio](https://github.com/dave-a-ctrl/dave-a-ctrl)

How much of a product survives a generative edit? This Python tool compares a reference render with an edited frame and a white-on-black paint mask.

## My contribution

I wanted to know when an image edit moves a product detail. I chose a known nine-pixel offset as a control and paired the displacement estimate with an edge overlay so an artist can check the result visually.

## Lighting study · copper coupe

![Strip lighting and softbox edit above the difference map and edge overlay](media/review.png)

The edit requested softer reflections on the hood and door. The inspector estimated a shift of **1.90 px left and 1.26 px down**, with an SSIM of **0.622**. Notice the bright patches on the windshield and door. A change in illumination can move visible edges even when the underlying shape stays fixed. These scores alone cannot establish geometry drift.

Both frames are ImageGen illustrations of a fictional coupe. The mask selects saturated copper pixels in the reference body region. The report crops to the paint area.

~~~sh
python inspect_cgi.py media/coupe.png media/softbox.png media/paint.png review.png
~~~

[Reference](media/coupe.png) · [Edited frame](media/softbox.png) · [Mask](media/paint.png) · [Measurements](media/metrics.json)

## Calibration · synthetic door

![Synthetic panel before and after a nine-pixel shift, with amplified differences and edge overlay](examples/comparison.png)

**Top** · Reference and candidate. **Bottom** · Absolute difference amplified 4× and edge overlay. Red marks reference edges, green marks candidate edges, and yellow indicates overlap.

## Reproduce the experiment

~~~sh
python -m pip install -r requirements.txt
python demo.py
python inspect_cgi.py examples/reference.png examples/candidate.png examples/mask.png review.png > metrics.json
~~~

The synthetic panel moves nine pixels right and changes paint color. The demo checks the recovered translation against that known offset and verifies an identical-image control. Running it regenerates the four PNGs in [examples](examples/).

## Reading the report

| Signal | Interpretation |
|---|---|
| dx_px, dy_px | Estimated displacement in the padded mask rectangle. Positive means right or down. |
| phase_response | Correlation peak strength. Inspect ambiguous or repetitive textures manually. |
| edge_p95_px | 95th percentile of bidirectional nearest-edge distances near the mask. |
| ssim | Grayscale structural similarity in the padded rectangle. Identical crops score 1. |
| median_delta_e00 | Median CIEDE2000 difference inside the eroded mask, excluding dark and bright reference pixels. |

Use equal-size 8-bit sRGB frames and a grayscale mask. Keep framing and exposure fixed. A shift can inflate color error because comparisons use the original pixel positions. A high score can still hide a changed badge. Inspect small features separately.

Adapted from my automotive render QA workflow. This demonstration runs on the CPU and uses synthetic data. Developed with AI assistance.

## Tests

Run `python -m unittest -v` from the repository root.

## Usage rights

The [MIT license](LICENSE) covers my Python code, tests and original code examples. Documentation, artwork, images and video are excluded from the code license. All rights reserved where applicable. Third-party components retain their own licenses.
