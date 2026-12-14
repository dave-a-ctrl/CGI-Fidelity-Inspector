"""Known translations of the synthetic panel. No files are modified."""
from pathlib import Path
import math
import cv2
import numpy as np
from inspect_cgi import read, compare


def measure():
    folder = Path(__file__).resolve().parent / "examples"
    ref = read(str(folder / "reference.png"))
    mask = read(str(folder / "mask.png"), cv2.IMREAD_GRAYSCALE)
    for x, y in [(0, 0), (2, 0), (0, -4), (-5, 3), (9, 0), (12, -6)]:
        shifted = np.roll(ref, (y, x), axis=(0, 1))
        metrics, _ = compare(ref, shifted, mask)
        dx, dy = metrics["dx_px"], metrics["dy_px"]
        yield x, y, dx, dy, math.hypot(dx-x, dy-y), metrics["ssim"]


if __name__ == "__main__":
    print("| Target (px) | Measured (px) | Error (px) | SSIM |")
    print("|---|---|---:|---:|")
    for x, y, dx, dy, error, ssim in measure():
        print(f"| ({x}, {y}) | ({dx:.3f}, {dy:.3f}) | {error:.3f} | {ssim:.3f} |")
