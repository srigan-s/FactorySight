from __future__ import annotations

import binascii
from pathlib import Path
import struct
import zlib

import numpy as np

try:
    import cv2
except ModuleNotFoundError:  # Allows sample assets to be generated before dependencies are installed.
    cv2 = None


OUTPUT_DIR = Path(__file__).resolve().parent
IMAGE_SIZE = (520, 760, 3)
BACKGROUND = (236, 239, 242)
PART_COLOR = (82, 92, 104)
HOLE_COLOR = BACKGROUND


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    samples = {
        "good_part.png": {},
        "missing_hole.png": {"holes": 1},
        "scratched_part.png": {"scratch": True},
        "oversized_part.png": {"size": (200, 104)},
        "undersized_part.png": {"size": (148, 78)},
        "rotated_part.png": {"angle": 15},
    }
    for filename, options in samples.items():
        image = create_part(**options)
        if cv2 is not None:
            cv2.imwrite(str(OUTPUT_DIR / filename), image)
        else:
            write_png(OUTPUT_DIR / filename, image)
        print(f"generated {filename}")


def create_part(
    size: tuple[int, int] = (170, 90),
    holes: int = 2,
    scratch: bool = False,
    angle: float = 0.0,
) -> np.ndarray:
    image = np.full(IMAGE_SIZE, BACKGROUND, dtype=np.uint8)
    center = (IMAGE_SIZE[1] // 2, IMAGE_SIZE[0] // 2)
    if cv2 is None:
        return create_part_without_cv2(image, center, size, holes, scratch, angle)

    rect = (center, size, angle)
    box = cv2.boxPoints(rect).astype(int)
    cv2.drawContours(image, [box], 0, PART_COLOR, -1)

    hole_offsets = [-size[0] * 0.25, size[0] * 0.25]
    for offset in hole_offsets[:holes]:
        point = rotate_point((center[0] + offset, center[1]), center, angle)
        cv2.circle(image, (int(point[0]), int(point[1])), 14, HOLE_COLOR, -1)

    if scratch:
        start = rotate_point((center[0] - 55, center[1] + 22), center, angle)
        end = rotate_point((center[0] + 58, center[1] - 20), center, angle)
        cv2.line(image, tuple(map(int, start)), tuple(map(int, end)), (20, 24, 28), 5)

    cv2.putText(
        image,
        "FactorySight AI sample",
        (24, 486),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (122, 132, 144),
        2,
        cv2.LINE_AA,
    )
    return image


def create_part_without_cv2(
    image: np.ndarray,
    center: tuple[int, int],
    size: tuple[int, int],
    holes: int,
    scratch: bool,
    angle: float,
) -> np.ndarray:
    yy, xx = np.mgrid[0 : image.shape[0], 0 : image.shape[1]]
    radians = np.deg2rad(angle)
    translated_x = xx - center[0]
    translated_y = yy - center[1]
    local_x = np.cos(radians) * translated_x + np.sin(radians) * translated_y
    local_y = -np.sin(radians) * translated_x + np.cos(radians) * translated_y
    rect_mask = (np.abs(local_x) <= size[0] / 2) & (np.abs(local_y) <= size[1] / 2)
    image[rect_mask] = PART_COLOR

    hole_offsets = [-size[0] * 0.25, size[0] * 0.25]
    for offset in hole_offsets[:holes]:
        hole_center = rotate_point((center[0] + offset, center[1]), center, angle)
        circle_mask = (xx - hole_center[0]) ** 2 + (yy - hole_center[1]) ** 2 <= 14**2
        image[circle_mask] = HOLE_COLOR

    if scratch:
        start = rotate_point((center[0] - 55, center[1] + 22), center, angle)
        end = rotate_point((center[0] + 58, center[1] - 20), center, angle)
        line_mask = distance_to_segment(xx, yy, start, end) <= 3.0
        image[line_mask] = (20, 24, 28)

    return image


def rotate_point(point: tuple[float, float], origin: tuple[int, int], angle: float) -> tuple[float, float]:
    radians = np.deg2rad(angle)
    ox, oy = origin
    px, py = point
    qx = ox + np.cos(radians) * (px - ox) - np.sin(radians) * (py - oy)
    qy = oy + np.sin(radians) * (px - ox) + np.cos(radians) * (py - oy)
    return float(qx), float(qy)


def distance_to_segment(
    xx: np.ndarray,
    yy: np.ndarray,
    start: tuple[float, float],
    end: tuple[float, float],
) -> np.ndarray:
    x1, y1 = start
    x2, y2 = end
    dx = x2 - x1
    dy = y2 - y1
    length_squared = dx * dx + dy * dy
    projection = ((xx - x1) * dx + (yy - y1) * dy) / max(length_squared, 1.0)
    projection = np.clip(projection, 0.0, 1.0)
    closest_x = x1 + projection * dx
    closest_y = y1 + projection * dy
    return np.sqrt((xx - closest_x) ** 2 + (yy - closest_y) ** 2)


def write_png(path: Path, image: np.ndarray) -> None:
    height, width, _channels = image.shape
    raw_rows = b"".join(b"\x00" + image[row].tobytes() for row in range(height))
    png = b"".join(
        [
            b"\x89PNG\r\n\x1a\n",
            png_chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)),
            png_chunk(b"IDAT", zlib.compress(raw_rows, level=9)),
            png_chunk(b"IEND", b""),
        ]
    )
    path.write_bytes(png)


def png_chunk(kind: bytes, data: bytes) -> bytes:
    checksum = binascii.crc32(kind + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", checksum)


if __name__ == "__main__":
    main()
