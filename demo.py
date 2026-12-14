"""A controlled translation and paint change on a synthetic test panel."""
from pathlib import Path

import cv2
import numpy as np
from inspect_cgi import compare

mask = np.zeros((200, 520), np.uint8)
cv2.fillConvexPoly(mask, np.array([[30, 72], [410, 25], [486, 50],
                                   [450, 152], [52, 174]]), 255)
y, x = np.indices(mask.shape)
brightness = 0.6 + 0.4 * np.exp(-((y + x * 0.09 - 95) / 17)**2)
frames = []
for color in [(55, 96, 235), (76, 158, 238)]:
    frame = np.full((*mask.shape, 3), (31, 24, 19), np.uint8)
    frame[mask > 0] = brightness[mask > 0, None] * color
    cv2.line(frame, (322, 38), (307, 158), (24, 18, 14), 3)
    cv2.ellipse(frame, (254, 77), (40, 8), -6, 0, 360, (44, 37, 31), -1)
    cv2.line(frame, (221, 80), (285, 73), (206, 214, 235), 3)
    frames.append(frame)
ref, edit = frames
edit = np.roll(edit, 9, axis=1)
baseline, _ = compare(ref, ref, mask)
assert baseline["ssim"] == 1 and baseline["median_delta_e00"] == 0
result, sheet = compare(ref, edit, mask)
assert abs(result["dx_px"] - 9) < 1 and result["median_delta_e00"] > 5
output = Path(__file__).resolve().parent / "examples"
output.mkdir(exist_ok=True)
for name, image in zip(("reference", "candidate", "mask", "comparison"),
                       (ref, edit, mask, sheet)):
    path = output / (name + ".png")
    if not cv2.imwrite(str(path), image):
        raise OSError(path)
print(result)
