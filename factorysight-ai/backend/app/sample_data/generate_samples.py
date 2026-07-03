from __future__ import annotations

import binascii
from pathlib import Path
import struct
import zlib

import numpy as np

try:
    import cv2
except ModuleNotFoundError:
    cv2 = None


OUTPUT_DIR = Path(__file__).resolve().parent
IMAGE_SIZE = (420, 640, 3)
BACKGROUND = (238, 241, 245)
DARK = (48, 57, 67)
BLUE = (210, 112, 42)
YELLOW = (52, 196, 236)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    samples = {
        "good_part.png": draw_round_spacer,
        "missing_hole.png": draw_rectangular_housing,
        "scratched_part.png": draw_colored_variant,
        "oversized_part.png": draw_oversized_part,
        "undersized_part.png": draw_undersized_part,
        "rotated_part.png": draw_mixed_bin,
    }
    for filename, drawer in samples.items():
        image = blank_image()
        drawer(image)
        write_image(OUTPUT_DIR / filename, image)
        print(f"generated {filename}")


def blank_image() -> np.ndarray:
    image = np.full(IMAGE_SIZE, BACKGROUND, dtype=np.uint8)
    if cv2 is not None:
        cv2.putText(
            image,
            "FactorySight QA station sample",
            (24, 390),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.64,
            (115, 124, 135),
            2,
            cv2.LINE_AA,
        )
    return image


def draw_round_spacer(image: np.ndarray) -> None:
    if cv2 is None:
        draw_circle_numpy(image, (320, 195), 78, DARK)
        return
    cv2.circle(image, (320, 195), 78, DARK, -1, cv2.LINE_AA)
    cv2.circle(image, (320, 195), 48, (72, 84, 96), 5, cv2.LINE_AA)
    cv2.circle(image, (320, 195), 18, BACKGROUND, -1, cv2.LINE_AA)


def draw_rectangular_housing(image: np.ndarray) -> None:
    if cv2 is None:
        image[140:255, 220:420] = DARK
        return
    box = cv2.boxPoints(((320, 197), (210, 118), -7)).astype(int)
    cv2.drawContours(image, [box], 0, DARK, -1, cv2.LINE_AA)
    cv2.rectangle(image, (258, 170), (382, 224), (72, 84, 96), 3, cv2.LINE_AA)


def draw_colored_variant(image: np.ndarray) -> None:
    if cv2 is None:
        image[130:260, 230:410] = BLUE
        return
    cv2.rectangle(image, (230, 130), (410, 260), BLUE, -1, cv2.LINE_AA)
    cv2.circle(image, (320, 195), 42, YELLOW, -1, cv2.LINE_AA)
    cv2.line(image, (245, 152), (395, 152), (235, 245, 250), 4, cv2.LINE_AA)


def draw_oversized_part(image: np.ndarray) -> None:
    if cv2 is None:
        image[25:360, 75:565] = DARK
        return
    cv2.rectangle(image, (75, 25), (565, 360), DARK, -1, cv2.LINE_AA)


def draw_undersized_part(image: np.ndarray) -> None:
    if cv2 is None:
        image[185:225, 300:340] = DARK
        return
    cv2.circle(image, (320, 205), 24, DARK, -1, cv2.LINE_AA)


def draw_mixed_bin(image: np.ndarray) -> None:
    if cv2 is None:
        image[145:255, 140:250] = DARK
        image[155:245, 390:500] = BLUE
        return
    cv2.circle(image, (195, 200), 62, DARK, -1, cv2.LINE_AA)
    cv2.rectangle(image, (390, 155), (500, 245), BLUE, -1, cv2.LINE_AA)


def draw_circle_numpy(image: np.ndarray, center: tuple[int, int], radius: int, color: tuple[int, int, int]) -> None:
    yy, xx = np.mgrid[0 : image.shape[0], 0 : image.shape[1]]
    mask = (xx - center[0]) ** 2 + (yy - center[1]) ** 2 <= radius**2
    image[mask] = color


def write_image(path: Path, image: np.ndarray) -> None:
    if cv2 is not None:
        cv2.imwrite(str(path), image)
    else:
        write_png(path, image)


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
