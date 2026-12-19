#!/usr/bin/env python3
"""
Generate installer icon files (logo.png, logo.ico, logo.icns) from the
original SONORA orange waveform, composited onto the midnight charcoal icon background.

Usage:
  python3 scripts/gen_icons.py

Inputs:
  assets/sonora/sonora-mark.svg — source mark rendered via cairosvg when available
  assets/sonora/sonora-mark.png — raw transparent PNG fallback

Outputs (written to the same resources directory):
  logo.png  — 512×512 charcoal circle + orange waveform  (Linux .deb / .rpm / AppImage)
  logo.ico  — multi-size ICO                      (Windows .msi)
  logo.icns — macOS icon bundle via iconutil       (macOS .dmg, macOS only)
"""

import os
import sys
import platform
import subprocess
import tempfile
from pathlib import Path
from io import BytesIO

REPO_ROOT = Path(__file__).parent.parent
RESOURCES = REPO_ROOT / "desktopApp" / "src" / "desktopMain" / "resources"

ICON_COLOR = (0x15, 0x14, 0x12, 255)

ICO_SIZES = [16, 32, 48, 64, 128, 256]

# Cache the original source mark before generated icons overwrite the desktop logo.
SOURCE_SVG = REPO_ROOT / "assets" / "sonora" / "sonora-mark.svg"
_original_png_bytes: bytes = (REPO_ROOT / "assets" / "sonora" / "sonora-mark.png").read_bytes()


def render_svg_to_rgba(size: int) -> "Image.Image":
    """Render the original SONORA mark to a transparent RGBA image at the given size."""
    from PIL import Image

    svg_path = SOURCE_SVG

    try:
        import cairosvg  # type: ignore
        png_bytes = cairosvg.svg2png(
            url=str(svg_path),
            output_width=size,
            output_height=size,
        )
        return Image.open(BytesIO(png_bytes)).convert("RGBA")
    except Exception:
        pass

    img = Image.open(BytesIO(_original_png_bytes)).convert("RGBA")
    if img.size != (size, size):
        img = img.resize((size, size), Image.LANCZOS)
    return img


def make_icon(canvas: int) -> "Image.Image":
    """Charcoal circle + orange SONORA waveform at 55 % scale, on a transparent canvas."""
    from PIL import Image, ImageDraw

    bg = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    draw = ImageDraw.Draw(bg)
    draw.ellipse([0, 0, canvas - 1, canvas - 1], fill=ICON_COLOR)

    logo_px = int(canvas * 0.55)
    logo = render_svg_to_rgba(logo_px)

    ox = (canvas - logo_px) // 2
    oy = (canvas - logo_px) // 2
    bg.paste(logo, (ox, oy), logo)
    return bg



def write_linux_png():
    img = make_icon(512)
    out = RESOURCES / "logo.png"
    img.save(str(out), "PNG")
    print(f"  logo.png  -> {out}")


def write_windows_ico():
    base = make_icon(256)
    out = RESOURCES / "logo.ico"
    base.save(
        str(out),
        format="ICO",
        sizes=[(s, s) for s in ICO_SIZES],
    )
    print(f"  logo.ico  -> {out}")


def write_macos_icns():
    """Requires macOS + iconutil (ships with Xcode Command Line Tools)."""
    with tempfile.TemporaryDirectory() as td:
        iconset = Path(td) / "icon.iconset"
        iconset.mkdir()

        # macOS standard iconset requires both 1× and 2× variants
        for base_size in [16, 32, 128, 256, 512]:
            make_icon(base_size).save(
                str(iconset / f"icon_{base_size}x{base_size}.png")
            )
            make_icon(base_size * 2).save(
                str(iconset / f"icon_{base_size}x{base_size}@2x.png")
            )

        out = RESOURCES / "logo.icns"
        result = subprocess.run(
            ["iconutil", "-c", "icns", str(iconset), "-o", str(out)],
            capture_output=True,
        )
        if result.returncode != 0:
            print(
                f"  iconutil failed: {result.stderr.decode().strip()}",
                file=sys.stderr,
            )
            sys.exit(1)
        print(f"  logo.icns -> {out}")



def main():
    try:
        from PIL import Image  # noqa: F401
    except ImportError as error:
        raise SystemExit("Pillow is required; install the pinned icon-generation dependency first") from error

    os_name = platform.system()
    print(f"Generating installer icons (platform={os_name})...")

    write_linux_png()

    if os_name == "Windows":
        write_windows_ico()
        if assets := os.environ.get("MSIX_ASSETS_DIR"):
            directory = Path(assets)
            directory.mkdir(parents=True, exist_ok=True)
            for size in (44, 50, 150):
                make_icon(size).save(directory / f"Logo{size}.png")
    elif os_name == "Darwin":
        write_macos_icns()

    print("Done.")


if __name__ == "__main__":
    main()
