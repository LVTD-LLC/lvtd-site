# /// script
# requires-python = ">=3.12"
# dependencies = ["fonttools[woff]==4.69.1", "resvg-py==0.5.0"]
# ///
"""Run with uv run scripts/media_kit.py after editing lvtd.svg or the prints."""

from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZipInfo

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from resvg_py import svg_to_bytes

STATIC = Path(__file__).resolve().parents[1] / "static"
BRAND = STATIC / "images/brand"
PRINTS = STATIC / "images/prints"
LOGO = (BRAND / "lvtd.svg").read_text()
INK = "#191a1d"
ORANGE = "#ff5024"
PAPER = "#fffaf6"


def svg(w, h, content, background="none"):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">'
        f'<rect width="{w}" height="{h}" fill="{background}"/>'
        f"{content}</svg>\n"
    )


def place(art, x, y, width, height):
    return art.replace(
        "<svg ", f'<svg x="{x}" y="{y}" width="{width}" height="{height}" ', 1
    )


def print_art(name, *bounds):
    art = (PRINTS / f"{name}.svg").read_text()
    if name == "coil":
        art = art.replace("0 0 104 90", "-14 0 132 90")
    return place(art, *bounds)


def label(text, x, y, size, anchor="start"):
    return (
        f'<text x="{x}" y="{y}" fill="{INK}" font-family="Geist" '
        f'font-size="{size}" letter-spacing="{-0.055 * size}" '
        f'text-anchor="{anchor}">{text}</text>'
    )


def card(title, motif, background):
    if motif == "knot":
        art = print_art(motif, 631, 68, 580, 494)
        heading = label("Independent", 72, 306, 72) + label(
            f'software studio<tspan fill="{ORANGE}">.</tspan>', 72, 384, 72
        )
    else:
        art = print_art(motif, 638, 100, 495, 430)
        heading = label(title, 72, 356, 119)
    return svg(
        1200,
        630,
        place(LOGO, 72, 67, 216, 63) + heading + art + label("lvtd.dev", 76, 550, 35),
        background,
    )


def header(width, height):
    # Keep the name and descriptor clear of profile photos and edge crops.
    return svg(
        width,
        height,
        print_art("knot", width - 430, height / 2 - 325, 770, 650)
        + print_art("knot", -330, height / 2 - 325, 770, 650)
        + place(LOGO, width / 2 - 222, height / 2 - 99, 444, 130)
        + label(
            "Independent software studio", width / 2, height / 2 + 96, 42, "middle"
        ),
        PAPER,
    )


def favicon_ico(sizes):
    # ICO directory followed by one PNG per size.
    directory = pack("<HHH", 0, 1, len(sizes))
    payload = b""
    for size, data in sizes.items():
        offset = 6 + 16 * len(sizes) + len(payload)
        directory += pack("<BBBBHHII", size, size, 0, 0, 1, 32, len(data), offset)
        payload += data
    return directory + payload


def build(font):
    files = {
        "lvtd.svg": LOGO.encode(),
        "README.txt": (BRAND / "README.txt").read_bytes(),
    }

    def png(name, art, width=None):
        files[f"{name}.png"] = svg_to_bytes(
            svg_string=art, width=width, skip_system_fonts=True, font_files=[str(font)]
        )

    ET.register_namespace("", "http://www.w3.org/2000/svg")
    heart = ET.fromstring(LOGO).find("./*[@id='fire-heart']")
    mark = svg(112, 112, ET.tostring(heart, encoding="unicode"))
    reverse = LOGO.replace(INK, "#ffffff")
    files["lvtd-reverse.svg"] = reverse.encode()
    files["lvtd-fire-heart.svg"] = mark.encode()
    png("lvtd", LOGO, 1536)
    png("lvtd-reverse", reverse, 1536)
    png("lvtd-fire-heart", mark, 512)
    for size in (16, 32, 48):
        png(f"favicon-{size}", mark, size)
    files["favicon.ico"] = favicon_ico(
        {size: files[f"favicon-{size}.png"] for size in (16, 32, 48)}
    )
    tile = svg(160, 160, place(mark, 24, 24, 112, 112), PAPER)
    png("apple-touch-icon", tile, 180)
    png("lvtd-avatar", tile, 1024)
    png("lvtd-social", card("", "knot", PAPER))
    png("lvtd-products", card("Products", "blocks", "#fff3e9"))
    png("lvtd-services", card("Services", "coil", "#f1eeff"))
    png("lvtd-blog", card("Blog", "pages", "#eaf6ef"))
    png("lvtd-x-header", header(1500, 500))
    png("lvtd-linkedin-header", header(1584, 396))
    png(
        "lvtd-square",
        svg(
            1080,
            1080,
            place(LOGO, 72, 70, 264, 77)
            + print_art("knot", 90, 150, 900, 760)
            + label("Independent software studio", 72, 986, 54)
            + label("lvtd.dev", 1008, 986, 42, "end"),
            PAPER,
        ),
    )
    with ZipFile(BRAND / "lvtd-media-kit.zip", "w") as archive:
        for name, data in files.items():
            (BRAND / name).write_bytes(data)
            archive.writestr(ZipInfo(name), data)


if __name__ == "__main__":
    with TemporaryDirectory() as temp:
        path = Path(temp) / "geist.ttf"
        geist = TTFont(STATIC / "fonts/geist-latin-wght-normal.woff2")
        geist.flavor = None
        instantiateVariableFont(geist, {"wght": 550}).save(path)
        build(path)
