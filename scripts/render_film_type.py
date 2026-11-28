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

# Compact line breaks define the canonical text. Each line sets its face, size and baseline.
FILMS = [
    ("potter", "Harry Potter and the Chamber of Secrets", [
        ("book", 31, 34, "It is not our abilities"),
        ("book", 31, 67, "that show what we truly are,"),
        ("italic", 35, 104, "it is our choices."),
    ]),
    ("casablanca", "Casablanca", [
        ("italic", 38, 99, "Here's looking at you, kid."),
    ]),
    ("forrest", "Forrest Gump", [
        ("typewriter", 23, 40, "Life is like a box of"),
        ("typewriter", 23, 70, "chocolates, you never know"),
        ("typewriter", 23, 100, "what you're gonna get."),
    ]),
    ("starwars", "Star Wars: A New Hope", [
        ("condensed", 39, 100, "May the Force be with you."),
    ]),
    ("oz", "The Wizard of Oz", [
        ("book", 40, 57, "There's no place"),
        ("italic", 45, 100, "like home."),
    ]),
    ("et", "E.T. the Extra-Terrestrial", [
        ("typewriter", 35, 100, "E.T. phone home."),
    ]),
    ("terminator", "The Terminator", [
        ("bold", 72, 104, "I'll be back."),
    ]),
]

# Split only the two longest quotations in the wide setting. A break follows
# the given phrase, so both editions draw exactly the same words.
WIDE_BREAKS = {"potter": "that show", "forrest": "chocolates,"}
WIDE_STYLES = {
    "potter": [("book", 36, 45), ("italic", 39, 89)],
    "casablanca": [("italic", 47, 86)],
    "forrest": [("typewriter", 22, 50), ("typewriter", 22, 84)],
    "starwars": [("condensed", 45, 87)],
    "oz": [("italic", 45, 86)],
    "et": [("typewriter", 40, 86)],
    "terminator": [("bold", 76, 91)],
}

SVG = "{http://www.w3.org/2000/svg}"
HREF = "{http://www.w3.org/1999/xlink}href"
NUMBER = re.compile(r"-?\d+\.\d+")
TYPE_MS = 52
HOLD_MS = 3220
ERASE_MS = 18
GAP_MS = 240


def compact_number(match):
    return f"{float(match.group()):.2f}".rstrip("0").rstrip(".")


def shape_line(font_dir, outlines, width, face, size, baseline, text):
    font, variation = FACES[face]
    # A shared 100-unit em lets different lines reuse the same glyph outlines.
    command = ["hb-view", "-O", "svg", "--ink", "--margin=0", "--background=none", "--font-size=100"]
    if variation:
        command.append(f"--variations={variation}")
    rendered = ET.fromstring(subprocess.check_output([*command, str(font_dir / font), text]))
    left = (width - float(rendered.attrib["width"]) * size / 100) / 2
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
            placements.append((glyph, x, y))
    transform = f"translate({left:.2f} {baseline}) scale({size / 100:g})"
    return text, transform, placements


def wide_lines(key, text):
    parts = [text]
    if key in WIDE_BREAKS:
        start, boundary, end = text.partition(WIDE_BREAKS[key])
        if not boundary:
            raise ValueError(f"Missing wide line break for {key}")
        parts = [start + boundary, end.lstrip()]
    return [(*style, part) for style, part in zip(WIDE_STYLES[key], parts, strict=True)]


def visibility_rule(name, start, end, cycle):
    # With step-end, an outline is either fully visible or fully hidden.
    on = f"0% {{ opacity: 0 }} {100*start/cycle:.6f}%" if start else "0%"
    return f"    @keyframes {name} {{ {on} {{ opacity: 1 }} {100*end/cycle:.6f}%, 100% {{ opacity: 0 }} }}"


def render(font_dir, compact, still=False):
    outlines = {}
    slides = []
    cues = []
    start = 0
    transcript = []
    width, height, credit_y = (384, 153, 137) if compact else (520, 140, 121)
    for index, (key, film, lines) in enumerate(FILMS[:1] if still else FILMS):
        full_line = " ".join(line[-1] for line in lines)
        transcript.append(f"{full_line} — {film}.")
        if not compact:
            lines = wide_lines(key, full_line)
        shaped = [shape_line(font_dir, outlines, width, *line) for line in lines]
        # Count shaped outlines across line breaks, so ligatures stay together.
        last = sum(len(placements) for _, _, placements in shaped) - 1
        erase_start = start + last * TYPE_MS + HOLD_MS
        end = erase_start + last * ERASE_MS
        cues.append((key, start, end))
        slide_style = "" if still else f' style="--cue:{key}"'
        slides.append(f'  <g id="{key}" class="slide" opacity="{int(index == 0)}"{slide_style}>')
        rank = 0
        for text, transform, placements in shaped:
            slides.append(f'    <g class="line" aria-label={quoteattr(text)} transform="{transform}">')
            uses = []
            for glyph, x, y in placements:
                cue = f"{key}-{rank}"
                cues.append((cue, start + rank * TYPE_MS, erase_start + (last - rank) * ERASE_MS))
                style = "" if still else f' style="--cue:{cue}"'
                uses.append(f'<use{style} xlink:href="#{glyph}" x="{x:.2f}" y="{y:.2f}"/>')
                rank += 1
            slides.extend(["      " + "".join(uses), "    </g>"])
        slides.append(f'    <text class="credit" text-anchor="middle" x="{width//2}" y="{credit_y}">{escape(film)}</text>\n  </g>')
        start = end + GAP_MS
    defs = [f'    <path id="{glyph}" d="{d}"/>' for d, glyph in outlines.items()]
    motion_css = [] if still else [
        '    @media (prefers-reduced-motion: no-preference) {',
        f'      .slide, .line use {{ animation: var(--cue) {start}ms step-end infinite }}',
        '    }',
        *(visibility_rule(*cue, start) for cue in cues),
    ]
    return "\n".join([
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'xml:lang="en" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title transcript">',
        '  <title id="title">Movie quotations</title>',
        f'  <desc id="transcript">{escape(" ".join(transcript))}</desc>',
        '''  <style>
    .line { fill: #3d3046 }
    .credit { fill: #675d70; font: 16.5px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif }
    @media (prefers-color-scheme: dark) {
      .line { fill: #e9e0ee }
      .credit { fill: #c0b5c9 }
    }''',
        *motion_css, '  </style>',
        "  <defs>", *defs, "  </defs>", *slides, "</svg>", "",
    ])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fonts", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parents[1] / "assets")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name in ("wide", "compact"):
        for variant in ("typewriter", "still"):
            output = args.output_dir / f"film-{variant}-{name}.svg"
            output.write_text(render(args.fonts, compact=name == "compact", still=variant == "still"), encoding="utf-8")
