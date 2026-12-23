"""Asset verification tests for optimized portfolio imagery."""

from pathlib import Path
import struct
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = REPO_ROOT / "assets" / "img"
DOCS_DIR = REPO_ROOT / "assets" / "docs"

MAX_IMAGE_BYTES = 256_000
MAX_DIMENSION = 1400

PORTRAIT_IMAGES = (
    "hero-teknofest.jpg",
    "field-console-ui.jpg",
    "field-dart-team.jpg",
    "outreach-podium.jpg",
)

LANDSCAPE_IMAGES = (
    "lab-turret-frame.jpg",
    "lab-bench-wiring.jpg",
    "og-card.jpg",
    "cert-yolov8-tracking.jpg",
    "cert-laser-air-defense.jpg",
)

PUBLICATION_PDFS = (
    "paper-yolov8-tracking.pdf",
    "paper-laser-air-defense.pdf",
    "cert-yolov8-tracking.pdf",
    "cert-laser-air-defense.pdf",
)


def parse_jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Return (width, height) from JPEG SOF marker bytes."""
    if not data.startswith(b"\xff\xd8"):
        raise ValueError("Invalid JPEG header")

    idx = 2
    length = len(data)
    sof_markers = {
        0xC0, 0xC1, 0xC2, 0xC3,
        0xC5, 0xC6, 0xC7,
        0xC9, 0xCA, 0xCB,
        0xCD, 0xCE, 0xCF,
    }

    while idx + 4 < length:
        if data[idx] != 0xFF:
            idx += 1
            continue
        while idx < length and data[idx] == 0xFF:
            idx += 1
        if idx >= length:
            break
        marker = data[idx]
        idx += 1

        if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
            continue
        if idx + 2 > length:
            break

        seg_len = struct.unpack(">H", data[idx : idx + 2])[0]
        if marker in sof_markers and idx + 7 <= length:
            height, width = struct.unpack(">HH", data[idx + 3 : idx + 7])
            return width, height

        idx += seg_len

    raise ValueError("JPEG SOF marker not found")


class TestPortfolioAssets(unittest.TestCase):
    def test_required_files_exist_and_within_size_budget(self) -> None:
        all_jpegs = PORTRAIT_IMAGES + LANDSCAPE_IMAGES
        for name in all_jpegs:
            path = IMG_DIR / name
            self.assertTrue(path.is_file(), f"Missing image: {path}")
            size = path.stat().st_size
            self.assertGreater(size, 5_000, f"Image suspiciously small: {name}")
            self.assertLessEqual(
                size, MAX_IMAGE_BYTES, f"{name} exceeds 250 KiB ({size} bytes)"
            )

        favicon = IMG_DIR / "favicon.svg"
        self.assertTrue(favicon.is_file(), "Missing favicon.svg")
        self.assertIn("<svg", favicon.read_text(encoding="utf-8"))

    def test_jpegs_have_no_exif_and_valid_dimensions(self) -> None:
        for name in PORTRAIT_IMAGES + LANDSCAPE_IMAGES:
            data = (IMG_DIR / name).read_bytes()
            self.assertNotIn(b"Exif\x00\x00", data, f"EXIF metadata left in {name}")
            width, height = parse_jpeg_dimensions(data)
            self.assertLessEqual(
                max(width, height),
                MAX_DIMENSION,
                f"{name} exceeds {MAX_DIMENSION}px ({width}x{height})",
            )

    def test_expected_orientations_and_og_card_exact_size(self) -> None:
        for name in PORTRAIT_IMAGES:
            width, height = parse_jpeg_dimensions((IMG_DIR / name).read_bytes())
            self.assertGreater(
                height, width, f"{name} must remain portrait ({width}x{height})"
            )

        for name in LANDSCAPE_IMAGES:
            width, height = parse_jpeg_dimensions((IMG_DIR / name).read_bytes())
            self.assertGreater(
                width, height, f"{name} must remain landscape ({width}x{height})"
            )

        og_w, og_h = parse_jpeg_dimensions((IMG_DIR / "og-card.jpg").read_bytes())
        self.assertEqual((og_w, og_h), (1200, 630))

    def test_publication_pdfs_exist_and_are_valid_pdf(self) -> None:
        for name in PUBLICATION_PDFS:
            path = DOCS_DIR / name
            self.assertTrue(path.is_file(), f"Missing publication PDF: {path}")
            data = path.read_bytes()
            self.assertGreater(len(data), 10_000, f"PDF suspiciously small: {name}")
            self.assertTrue(data.startswith(b"%PDF-"), f"Invalid PDF header in {name}")


if __name__ == "__main__":
    unittest.main()
