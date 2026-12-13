"""Compare registered 8-bit renders. All coordinates use reference pixels."""
import argparse
import json

import cv2
import numpy as np
from skimage.color import deltaE_ciede2000, rgb2lab
from skimage.metrics import structural_similarity


def read(path, mode=cv2.IMREAD_COLOR):
    image = cv2.imread(path, mode)
    if image is None:
        raise ValueError(f"Cannot read {path}")
    return image


def edges(gray):
    return cv2.Canny(cv2.GaussianBlur(gray, (3, 3), 0), 60, 150)


def compare(ref, edit, mask):
    if ref.shape != edit.shape or mask.shape != ref.shape[:2]:
        raise ValueError("Both frames and the mask must have identical dimensions")
    x, y, w, h = cv2.boundingRect(mask)
    if min(w, h) < 7:
        raise ValueError("Provide a nonempty mask at least 7 pixels wide and high")
    roi = np.s_[max(0, y-10):y+h+10, max(0, x-10):x+w+10]
    gray = [cv2.cvtColor(im, cv2.COLOR_BGR2GRAY) for im in (ref, edit)]
    first, second = [g[roi] for g in gray]
    (dx, dy), response = cv2.phaseCorrelate(
        first.astype(np.float32), second.astype(np.float32)
    )
    lab, candidate = [rgb2lab(im[:, :, ::-1]) for im in (ref, edit)]
    interior = cv2.erode(mask, np.ones((5, 5), np.uint8)) > 0
    valid = interior & (lab[:, :, 0] > 12) & (lab[:, :, 0] < 92)
    if not valid.any():
        raise ValueError("No midtone pixels left inside mask")
    delta = deltaE_ciede2000(lab[valid], candidate[valid])
    e1, e2 = map(edges, gray)
    region = cv2.dilate(mask, np.ones((15, 15), np.uint8)) > 0
    distances = []
    for source, target in ((e1, e2), (e2, e1)):
        selected = (source > 0) & region
        if not selected.any():
            raise ValueError("No measurable edges near mask")
        distances.append(cv2.distanceTransform(255-target, cv2.DIST_L2, 3)[selected])
    report = {
        "dx_px": dx, "dy_px": dy, "phase_response": response,
        "edge_p95_px": float(np.percentile(np.concatenate(distances), 95)),
        "ssim": float(structural_similarity(first, second, data_range=255)),
        "median_delta_e00": float(np.median(delta)),
    }
    overlay = cv2.merge([np.zeros_like(e1), e2, e1])
    diff = cv2.convertScaleAbs(cv2.absdiff(ref, edit), alpha=4)
    sheet = np.vstack([np.hstack([i[roi] for i in pair])
                       for pair in ((ref, edit), (diff, overlay))])
    return report, sheet


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("reference", "candidate", "mask", "output_png"):
        parser.add_argument(key)
    args = parser.parse_args()
    binary = read(args.mask, cv2.IMREAD_GRAYSCALE)
    metrics, image = compare(read(args.reference), read(args.candidate),
                             cv2.threshold(binary, 127, 255, cv2.THRESH_BINARY)[1])
    if not cv2.imwrite(args.output_png, image):
        raise OSError(args.output_png)
    print(json.dumps(metrics, indent=2, allow_nan=False))
