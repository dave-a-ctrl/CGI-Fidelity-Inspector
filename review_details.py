"""Review fixed-frame details after an AI edit. No network or model required."""
import argparse
import base64
import html
import json
from pathlib import Path

import cv2
import numpy as np

from inspect_cgi import edges, read


def review(reference, candidate, boxes, tolerance=2):
    if reference.shape != candidate.shape:
        raise ValueError("Align the two frames at the same resolution first")
    if not isinstance(boxes, dict) or not boxes:
        raise ValueError("Provide at least one named region")
    if not np.isfinite(tolerance) or tolerance < 0:
        raise ValueError("Tolerance must be finite and nonnegative")
    height, width = reference.shape[:2]
    maps = [edges(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY))
            for frame in (reference, candidate)]
    rows = []
    for name, box in boxes.items():
        if not isinstance(box, list) or len(box) != 4 or any(type(v) != int for v in box):
            raise ValueError(f"{name} needs four integer coordinates")
        x, y, w, h = box
        if min(x, y) < 0 or min(w, h) < 1 or x+w > width or y+h > height:
            raise ValueError(f"{name} outside the frame")
        a, b = [m[y:y+h, x:x+w] for m in maps]

        def unmatched(source, target):
            if not source.any():
                return None
            if not target.any():
                return 100.0
            distances = cv2.distanceTransform(255-target, cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
            return round(100 * float(np.mean(distances[source > 0] > tolerance)), 2)

        rows.append(dict(name=name, box=box, missing_pct=unmatched(a, b),
                         added_pct=unmatched(b, a)))
    return rows


def report(paths, rows, tolerance):
    def percent(value):
        return "No edges" if value is None else f"{value:.2f}%"

    page = ['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>CGI Fidelity Inspector | Detail review</title>
<style>
body{background:#121519;color:#f6f1e9;font:16px/1.5 system-ui;margin:auto;max-width:980px;padding:4vw}
h1{font-size:clamp(2rem,5vw,4rem);line-height:1.05;margin:.4em 0}
p{color:#c6cbd3;max-width:72ch}b{color:#ffb378}
section{border-top:1px solid #48505c;margin:2em 0}
article{display:grid;grid-template-columns:1fr 1fr;gap:12px}
svg{display:block;width:100%;height:auto;background:black;margin-top:8px}
</style><body><b>CGI FIDELITY INSPECTOR</b><h1>Review the AI edit</h1>''',
            f"<p>Edge pixels without a match within {tolerance:g} px in each detail. "
            "Compare shapes and patterns by eye. Reflections can change these numbers.</p>"]
    page.append('<svg style="position:absolute;width:0;height:0"><defs>')
    for i, path in enumerate(paths):
        encoded = base64.b64encode(path.read_bytes()).decode("ascii")
        mime = "png" if path.suffix.lower() == ".png" else "jpeg"
        height, width = read(str(path)).shape[:2]
        page.append(f'<image id="frame{i}" width="{width}" height="{height}" '
                    f'href="data:image/{mime};base64,{encoded}"/>')
    page.append("</defs></svg>")
    for row in rows:
        x, y, w, h = row["box"]
        page.append(f'<section><h2>{html.escape(row["name"])}</h2><article>')
        for i, (label, key) in enumerate([("Reference · missing", "missing_pct"),
                                           ("AI edit · added", "added_pct")]):
            page.append(f'<div>{label} <b>{percent(row[key])}</b>'
                        f'<svg viewBox="{x} {y} {w} {h}" style="aspect-ratio:{w}/{h};overflow:hidden">'
                        f'<use href="#frame{i}"/></svg></div>')
        page.append("</article></section>")
    return "".join(page) + "</body></html>"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("reference", "candidate", "regions"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--tolerance", type=float, default=2)
    parser.add_argument("--html", type=Path)
    args = parser.parse_args()
    paths = [args.reference, args.candidate]
    if any(p.suffix.lower() not in (".png", ".jpg", ".jpeg") for p in paths):
        parser.error("Use PNG or JPEG files")
    boxes = json.loads(args.regions.read_text(encoding="utf-8-sig"))
    rows = review(read(str(paths[0])), read(str(paths[1])), boxes, args.tolerance)
    if args.html:
        if args.html.suffix.lower() != ".html" or args.html.resolve() == args.regions.resolve():
            parser.error("Choose a separate HTML output")
        args.html.write_text(report(paths, rows, args.tolerance), encoding="utf-8")
    print(json.dumps(dict(tolerance_px=args.tolerance, details=rows), indent=2))
