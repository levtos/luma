"""Draw the shipped image folders as ZIP files for the release (#34, E2).

    uv run python scripts/build_images.py <directory>

Nothing here is a photo: every picture is calculated from a few colours. Each ZIP
holds numbered PNG files for one folder source of image-colors.
"""

import struct
import sys
import zipfile
import zlib
from pathlib import Path

WIDTH, HEIGHT = 320, 180
type RGB = tuple[int, int, int]

# Where the five measuring fields sit: front, right front, right back, back, left.
ANCHORS = ((0.5, 0.05), (0.95, 0.2), (0.95, 0.8), (0.5, 0.95), (0.05, 0.5))
SEASONS: dict[str, tuple[RGB, ...]] = {
    "private-time": (
        (255, 0, 40),
        (155, 0, 12),
        (230, 0, 65),
        (210, 0, 96),
        (255, 48, 9),
    ),
    "fruehling": (
        (120, 220, 60),
        (255, 120, 170),
        (255, 215, 60),
        (60, 200, 110),
        (170, 130, 255),
    ),
    "sommer": (
        (30, 140, 255),
        (255, 200, 0),
        (0, 190, 170),
        (255, 120, 20),
        (80, 190, 255),
    ),
    "herbst": (
        (255, 120, 0),
        (210, 40, 20),
        (255, 170, 20),
        (150, 30, 90),
        (230, 80, 10),
    ),
    "winter": (
        (40, 90, 255),
        (0, 170, 190),
        (90, 60, 230),
        (60, 150, 255),
        (140, 90, 240),
    ),
    "standard": (
        (255, 150, 40),
        (255, 110, 20),
        (240, 90, 30),
        (255, 170, 60),
        (255, 130, 30),
    ),
}
# Dawn: dark red over orange to a warm white.
SUNRISE: tuple[RGB, ...] = (
    (70, 0, 0),
    (160, 10, 0),
    (255, 70, 0),
    (255, 140, 30),
    (255, 200, 120),
    (255, 242, 228),
)
SUNRISE_FRAMES = 30


def season_frame(
    colours: tuple[RGB, ...], number: int, width: int, height: int
) -> bytes:
    """Soft areas, one per measuring field; each picture moves the colours on."""
    turned = [colours[(index + number) % len(colours)] for index in range(len(ANCHORS))]
    pixels = bytearray()
    for row in range(height):
        for column in range(width):
            x, y = (column + 0.5) / width, (row + 0.5) / height
            weights = [
                1 / ((x - ax) ** 2 + (y - ay) ** 2 + 0.002) ** 3 for ax, ay in ANCHORS
            ]
            total = sum(weights)
            pixels += bytes(
                round(
                    sum(
                        w * colour[i] for w, colour in zip(weights, turned, strict=True)
                    )
                    / total
                )
                for i in range(3)
            )
    return bytes(pixels)


def sunrise_frame(number: int, width: int, height: int) -> bytes:
    """One step of the dawn; the horizon is a little ahead of the sky."""
    pixels = bytearray()
    for row in range(height):
        done = number / (SUNRISE_FRAMES - 1)
        ahead = 0.08 * (row + 0.5) / height * (1 - done)
        at = (done + ahead) * (len(SUNRISE) - 1)
        first = min(int(at), len(SUNRISE) - 2)
        share = at - first
        colour = bytes(
            round(a + (b - a) * share)
            for a, b in zip(SUNRISE[first], SUNRISE[first + 1], strict=True)
        )
        pixels += colour * width
    return bytes(pixels)


def png(pixels: bytes, width: int, height: int) -> bytes:
    def chunk(kind: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + kind
            + data
            + struct.pack(">I", zlib.crc32(kind + data))
        )

    lines = b"".join(
        b"\0" + pixels[row * width * 3 : (row + 1) * width * 3] for row in range(height)
    )
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(lines, 9))
        + chunk(b"IEND", b"")
    )


def build(directory: Path) -> list[Path]:
    directory.mkdir(parents=True, exist_ok=True)
    folders = {
        name: [season_frame(colours, n, WIDTH, HEIGHT) for n in range(len(ANCHORS))]
        for name, colours in SEASONS.items()
    }
    folders["sonnenaufgang"] = [
        sunrise_frame(n, WIDTH, HEIGHT) for n in range(SUNRISE_FRAMES)
    ]
    written = []
    for name, frames in folders.items():
        path = directory / f"luma-{name}.zip"
        with zipfile.ZipFile(path, "w") as archive:
            for number, frame in enumerate(frames, start=1):
                # A fixed date: the same script gives the same archive.
                entry = zipfile.ZipInfo(f"{number}.png", (2030, 1, 1, 0, 0, 0))
                archive.writestr(entry, png(frame, WIDTH, HEIGHT))
        written.append(path)
    return written


if __name__ == "__main__":
    for found in build(Path(sys.argv[1])):
        print(found.name, found.stat().st_size)
