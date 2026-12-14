# CGI Fidelity Inspector

[![Image checks](https://github.com/dave-a-ctrl/CGI-Fidelity-Inspector/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/dave-a-ctrl/CGI-Fidelity-Inspector/actions/workflows/checks.yml)

[Portfolio](https://github.com/dave-a-ctrl/dave-a-ctrl) · [Run the review](#review-an-ai-edit) · [Calibration](#translation-benchmark)

An AI lighting edit can soften a reflection and redraw a wheel spoke in the same pass. I compare the details that should survive the edit before deciding whether to keep the result.

![Reference and AI-edited front rim side by side in the detail report](media/rim-review.png)

In this fictional coupe study, I asked for softer lighting. Check the spoke ends near the hub. **14.15% of reference edge pixels** on the front rim had no match within two pixels in the edit. The reverse check found **8.78%** unmatched in the edit. These figures describe edge pixels. They cannot tell how many spokes changed or whether to approve the image.

## Review an AI edit

~~~sh
python -m pip install -r requirements.txt
python review_details.py media/coupe.png media/softbox.png media/details.json --html review.html > details-report.json
~~~

Open `review.html` locally. It shows the two rims, headlamp and grille side by side with their reference views. Both full images are embedded in the file. Keep the report private when using production renders.

1. Export two aligned PNG or JPEG files at the same size and framing. Check camera alignment before interpreting the numbers.
2. Copy [details.json](media/details.json) and mark the details that must stay faithful. Each rectangle is `[left, top, width, height]` in pixels from the top left. For example, add a badge or a door seam. Leave out areas where a change is intentional.
3. Replace the three input paths above. Use `--tolerance 2` to allow a two-pixel search radius, or adjust it for the output resolution.
4. Compare the shapes by eye. Look for altered spoke patterns, lamp outlines and panel gaps. Check suspicious changes against the original render before approving the edit.

**Missing** measures the share of reference edges without a nearby edited edge. **Added** reverses the search. Each region is evaluated independently using grayscale Canny edges. A blank source region returns `null` for that direction. Repeating patterns can hide changes, and highlights can create false alarms. The tool runs on CPU and requires no model or external service.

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

## Translation benchmark

Run `python benchmark.py` after installing the requirements. The script shifts the same 520 × 200 synthetic panel by known integer offsets with NumPy roll, keeping the mask fixed and the paint unchanged. Positive X points right and positive Y points down. Error is the Euclidean distance between the recovered and target displacement vectors.

| Target (px) | Measured (px) | Error (px) | SSIM |
|---|---|---:|---:|
| (0, 0) | (0.000, 0.000) | 0.000 | 1.000 |
| (2, 0) | (1.917, 0.001) | 0.083 | 0.950 |
| (0, -4) | (-0.011, -4.002) | 0.011 | 0.842 |
| (-5, 3) | (-5.020, 2.999) | 0.020 | 0.834 |
| (9, 0) | (8.995, -0.003) | 0.006 | 0.876 |
| (12, -6) | (11.920, -5.990) | 0.080 | 0.766 |

The largest error here was **0.083 px**. The test allows 0.25 px per vector to accommodate library differences. SSIM drops as the panel moves, even when the displacement estimate is accurate. The separate 9 px calibration above also changes the paint, which explains the different result. These six cases measure translation on one controlled image. They say little about reflections, perspective or local deformation on real vehicles.

## Tests

Run `python -m unittest -v` from the repository root.

## Usage rights

The [MIT license](LICENSE) covers my Python code, tests and original code examples. Documentation, artwork, images and video are excluded from the code license. All rights reserved where applicable. Third-party components retain their own licenses.
