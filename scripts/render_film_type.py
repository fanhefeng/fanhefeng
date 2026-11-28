"""Render the profile's movie lettering using hb-view (HarfBuzz) and Python 3.

Pass a directory containing the five Google Fonts TTFs named in FACES.
Only the shaped letter outlines are included in the finished SVG.
"""

import argparse
import re
import subprocess
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape, quoteattr

FACES = {
    "book": ("CormorantGaramond[wght].ttf", "wght=650"),
    "italic": ("CormorantGaramond-Italic[wght].ttf", "wght=650"),
    "typewriter": ("CourierPrime-Regular.ttf", ""),
    "condensed": ("BarlowCondensed-SemiBold.ttf", ""),
    "bold": ("BarlowCondensed-Bold.ttf", ""),
}

# Each line sets its face, size, baseline and text. The title stays in a single style.
FILMS = [
    ("potter", "Harry Potter and the Chamber of Secrets", 133, [
        ("book", 31, 29, "It is not our abilities"),
        ("book", 31, 62, "that show what we truly are,"),
        ("italic", 35, 99, "it is our choices."),
    ]),
    ("casablanca", "Casablanca", 106, [
        ("italic", 38, 72, "Here's looking at you, kid."),
    ]),
    ("forrest", "Forrest Gump", 126, [
        ("typewriter", 23, 32, "Life is like a box of"),
        ("typewriter", 23, 61, "chocolates, you never know"),
        ("typewriter", 23, 90, "what you're gonna get."),
    ]),
    ("starwars", "Star Wars: A New Hope", 107, [
        ("condensed", 39, 70, "May the Force be with you."),
    ]),
    ("oz", "The Wizard of Oz", 123, [
        ("book", 40, 48, "There's no place"),
        ("italic", 45, 91, "like home."),
    ]),
    ("et", "E.T. the Extra-Terrestrial", 106, [
        ("typewriter", 35, 70, "E.T. phone home."),
    ]),
    ("terminator", "The Terminator", 116, [
        ("bold", 72, 82, "I'll be back."),
    ]),
]

SVG = "{http://www.w3.org/2000/svg}"
HREF = "{http://www.w3.org/1999/xlink}href"
NUMBER = re.compile(r"-?\d+\.\d+")


def compact_number(match):
    return f"{float(match.group()):.2f}".rstrip("0").rstrip(".")


def shape_line(font_dir, outlines, face, size, baseline, text):
    font, variation = FACES[face]
    # A shared 100-unit em lets different lines reuse the same glyph outlines.
    command = ["hb-view", "-O", "svg", "--margin=0", "--background=none", "--font-size=100"]
    if variation:
        command.append(f"--variations={variation}")
    rendered = ET.fromstring(subprocess.check_output([*command, str(font_dir / font), text]))
    glyph_ids = {}
    for group in rendered.findall(f"{SVG}defs/{SVG}g/{SVG}g"):
        path = group.find(f"{SVG}path")
        if path is not None and path.get("d"):
            drawing = NUMBER.sub(compact_number, path.attrib["d"])
            glyph_ids["#" + group.attrib["id"]] = outlines.setdefault(drawing, f"g{len(outlines)}")

    uses = rendered.findall(f"{SVG}g/{SVG}use")
    font_baseline = float(uses[0].attrib["y"])
    placements = []
    for use in uses:
        glyph = glyph_ids.get(use.attrib[HREF])
        if glyph:
            x = float(use.attrib["x"])
            y = float(use.attrib["y"]) - font_baseline
            placements.append(f'<use xlink:href="#{glyph}" x="{x:.2f}" y="{y:.2f}"/>')
    return (
        f'    <g class="line" aria-label={quoteattr(text)} '
        f'transform="translate(3 {baseline}) scale({size / 100:g})">\n      '
        + "".join(placements) + "\n    </g>"
    )


def render(font_dir):
    outlines = {}
    slides = []
    transcript = []
    for index, (key, film, credit_y, lines) in enumerate(FILMS):
        full_line = " ".join(line[-1] for line in lines)
        transcript.append(f"{full_line} — {film}.")
        slides.append(f'  <g id="{key}" class="slide" opacity="{int(index == 0)}" style="--start:{8*index}s">')
        slides.extend(shape_line(font_dir, outlines, *line) for line in lines)
        slides.append(f'    <text class="credit" x="3" y="{credit_y}">{escape(film)}</text>\n  </g>')
    defs = [f'    <path id="{glyph}" d="{d}"/>' for d, glyph in outlines.items()]
    return "\n".join([
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        'xml:lang="en" width="384" height="147" viewBox="0 0 384 147" role="img" aria-labelledby="title transcript">',
        '  <title id="title">Movie quotations</title>',
        f'  <desc id="transcript">{escape(" ".join(transcript))}</desc>',
        '''  <style>
    .line { fill: #3d3046 }
    .credit { fill: #675d70; font: 16.5px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif }
    @media (prefers-color-scheme: dark) {
      .line { fill: #e9e0ee }
      .credit { fill: #c0b5c9 }
    }
    @media (prefers-reduced-motion: no-preference) {
      .slide { animation: cut 56s step-end infinite; animation-delay: var(--start) }
    }
    @keyframes cut { 0% { opacity: 1 } 14.285714%, 100% { opacity: 0 } }
  </style>''',
        "  <defs>", *defs, "  </defs>", *slides, "</svg>", "",
    ])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fonts", type=Path)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parents[1] / "assets/film-type.svg")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render(args.fonts), encoding="utf-8")
