"""Plot a grid of mean absolute RGB differences for two fixed-camera frames."""
import argparse
from pathlib import Path

import cv2
import numpy as np


def grid(a, b, block=24):
    if a.shape != b.shape or a.ndim != 3 or a.shape[2] != 3:
        raise ValueError("Use two RGB frames of the same dimensions")
    h, w = a.shape[:2]
    if block < 1 or h % block or w % block:
        raise ValueError("Tile size must divide both dimensions")
    return cv2.absdiff(a, b).reshape(h//block, block, w//block, block, 3).mean(axis=(1, 3, 4))


def plot(values, path):
    # Fixed scale across runs. Only the display clips at 40.
    levels = np.rint(np.clip(values / 40, 0, 1) * 255).astype(np.uint8)
    tiles = cv2.applyColorMap(levels, cv2.COLORMAP_INFERNO)
    chart = cv2.resize(tiles, (1280, 720), interpolation=cv2.INTER_NEAREST)
    canvas = np.full((870, 1344, 3), (25, 20, 19), np.uint8)
    canvas[78:798, 32:1312] = chart
    ramp = np.linspace(0, 255, 400, dtype=np.uint8)[None, :]
    canvas[821:841, 830:1230] = cv2.applyColorMap(ramp, cv2.COLORMAP_INFERNO)
    for x, y, label, size in [(32, 50, "TIRE CONTACT   /   Absolute change", 1),
                               (32, 840, "Mean RGB difference per tile   /   8-bit channels", .64),
                               (794, 840, "0", .7), (1245, 840, "40+", .7)]:
        cv2.putText(canvas, label, (x, y), cv2.FONT_HERSHEY_SIMPLEX, size,
                    (238, 238, 238), 1, cv2.LINE_AA)
    if not cv2.imwrite(str(path), canvas):
        raise OSError(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("--out", type=Path, default=Path("contact-map.png"))
    args = parser.parse_args()
    if args.out.suffix.lower() != ".png" or args.out.resolve() in (
            Path(args.before).resolve(), Path(args.after).resolve()):
        parser.error("Choose a separate PNG output")
    frames = [cv2.imread(p) for p in (args.before, args.after)]
    if any(f is None for f in frames):
        parser.error("Both frames must be readable")
    values = grid(*frames)
    print(f"Mean absolute difference {values.mean():.3f} / 255")
    plot(values, args.out)
