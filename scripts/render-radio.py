"""Render FHF FM's responsive profile illustrations with the Python standard library.

Run from anywhere after placing this script in the repository's scripts/ directory.
Edit the three strings in SLOGANS to change what plays on the station.
The four SVGs are written to assets/radio/, or to the directory passed to --output.
"""

import argparse
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

THEMES = {
    "day": dict(
        paper="#f7efda", ink="#30213d", accent="#643ba0", muted="#6a5868",
        line="#c5b79f", sun="#f0c979", sky="#9b78ac", shadow="#d9c9ac",
        body="#8d70b6", side="#674d8a", top="#c2aada", panel="#f3e8cf",
        lens="#3d2a4b", tick="#eee2c5", hand="#ff815d", white="#fff5df",
        mark="#d45735", lamp="#ca5337",
    ),
    "night": dict(
        paper="#211b30", ink="#f6ecd9", accent="#c9a9fa", muted="#c2b6cb",
        line="#55465f", sun="#b498cd", sky="#8b7e9b", shadow="#15111e",
        body="#7c6493", side="#554363", top="#aa95bd", panel="#ccb9c9",
        lens="#f5be78", tick="#533646", hand="#9a364e", white="#fdf0d9",
        mark="#ffb47c", lamp="#ffbe7f",
    ),
}
SLOGANS = ["Tech Otakus Save the World", "Right after this commit.", "And one more song."]


def station_logo():
    return '''
    <g aria-hidden="true">
      <path fill="var(--ink)" d="M0 0H72V17H23v19h42v17H23v34H0z M83 0h23v34h30V0h23v87h-23V53h-30v34H83z M171 0h72v17h-49v19h42v17h-42v34h-23z"/>
      <text x="247" y="86" fill="var(--accent)" font-family="Georgia,Times New Roman,serif" font-weight="bold" font-style="italic" font-size="94" letter-spacing="-9">fm</text>
    </g>'''


def receiver(night):
    outline = "#31283c"
    dial_ticks = "".join(
        f'<path d="M{x} 0v{10 if index % 5 == 0 else 4}"/>'
        for index, x in enumerate(range(0, 247, 5))
    )
    knobs = []
    for x, rotation in [(186, 30), (244, -45)]:
        knobs.append(f'''<g transform="translate({x} 103)">
            <ellipse cy="2" rx="22" ry="22" fill="#58465e"/>
            <circle r="21" fill="#9e879b" stroke="{outline}" stroke-width="2"/>
            <circle r="17.6" fill="var(--panel)" stroke="{outline}" stroke-width="1.3"/>
            <path d="M-12 10a15 15 0 0 1 2-23" fill="none" stroke="var(--white)" stroke-width="1.6" stroke-linecap="round"/>
            <path transform="rotate({rotation})" d="M0-14v6" stroke="{outline}" stroke-width="3.4" stroke-linecap="round"/>
        </g>''')
    # Cat in the late session. Two upright ears and the upward-curving tail remain legible at small scales.
    late_cat = '''<g fill="#292333" stroke="#b29dbb" stroke-width=".8">
       <path d="M77-9q-5-9 0-17l2-4 1-10 7 6q3-1 6 0l6-6 1 11q4 6 3 13l3 7Z"/>
       <path d="M101-10q18-1 17-13-.2-5-3-8 7 1 7 9 1 16-19 16Z"/>
       <path d="M83-28h2m7 0h2" stroke="#ffcb8d" stroke-linecap="round" stroke-width="1.8"/>
    </g>''' if night else ''
    return f'''
    <g stroke-linejoin="round">
      <ellipse cx="151" cy="155" rx="158" ry="8" fill="var(--shadow)"/>
      <g stroke-linecap="round">
        <path d="M178 -5 284 -88" fill="none" stroke="{outline}" stroke-width="4.5"/>
        <path d="M179 -6 283 -88" fill="none" stroke="#b8a7bd" stroke-width="1.6"/>
        <path d="M218 -36 222 -40" stroke="{outline}" stroke-width="4.8"/><circle cx="284" cy="-88" r="3" fill="{outline}"/>
      </g>
      <path d="M9 142h27v12H14q-5 0-5-5zm232 0h29v9q0 3-5 3h-24z" fill="{outline}"/>
      <path d="M17 -3 32 -12h246q7 0 12 6l9 11-18 9H11Z" fill="var(--top)" stroke="{outline}" stroke-width="2.5"/>
      <path d="M77 -10h81l5 4H69z" fill="#8b779a" stroke="{outline}" stroke-width="1"/>
      <path d="M189 -9h13l3 3h-16zm18 0h12l4 3h-16z" fill="var(--white)" stroke="{outline}"/>
      {late_cat}
      <path d="M269 1 291-5q7 1 7 10v121q0 7-5 12l-12 10-13-9z" fill="var(--side)" stroke="{outline}" stroke-width="2.5"/>
      <rect x="0" y="0" width="285" height="149" rx="13" fill="var(--body)" stroke="{outline}" stroke-width="2.8"/>
      <rect x="6" y="6" width="273" height="137" rx="9" fill="var(--panel)" stroke="{outline}" stroke-width="1.8"/>
      <rect x="13" y="13" width="259" height="45" rx="3" fill="var(--lens)" stroke="{outline}" stroke-width="2"/>
      <g transform="translate(19 19)" stroke="var(--tick)" stroke-width="1.2">{dial_ticks}</g>
      <g font-family="Menlo,Consolas,monospace" font-size="8" fill="var(--tick)">
        <text x="20" y="43">88</text><text x="76" y="43">92</text><text x="131" y="43">96</text><text x="185" y="43">100</text><text x="244" y="43">108</text>
      </g>
      <path d="M16 48h252" stroke="var(--tick)" stroke-width=".6" opacity=".7"/>
      <path d="M160 15v34" stroke="var(--hand)" stroke-width="2.7"/>
      <rect x="156" y="48" width="8" height="4" rx="1.5" fill="var(--hand)"/>
      <rect x="15" y="68" width="139" height="62" rx="3" fill="url(#grille)"/>
      <path d="M160 67v65" stroke="{outline}" opacity=".35"/>
      {''.join(knobs)}
      <circle cx="180" cy="70" r="2.5" fill="var(--lamp)" stroke="{outline}" stroke-width=".7"/>
      <path d="M186 70h18" stroke="{outline}" opacity=".55" stroke-width="1.2"/>
      <g stroke="{outline}" stroke-width="1.4" opacity=".75"><path d="M288 21v104m4-109v105m3-106v101"/></g>
    </g>'''

def render_svg(theme, mobile):
    palette = THEMES[theme]
    night = theme == "night"
    w, h = (560, 302) if mobile else (960, 320)
    unit_x, unit_y, scale = (303, 94, .75) if mobile else (545, 117, 1.1)
    title_x, title_y, title_scale = (25, 83, .60) if mobile else (42, 88, 1.07)
    text_x, text_y, text_size = (26, 272, 26) if mobile else (44, 249, 25)
    mast_x, mast_y = (26, 43) if mobile else (44, 49)
    dotx, doty = (462, 263) if mobile else (44, 272)
    cx, cy, cr = (429, 95, 62) if mobile else (745, 119, 94)
    css = '''
      .mono { font-family: "SFMono-Regular", Menlo, Consolas, "Liberation Mono", monospace; }
      .slogan { font-family: "Avenir Next", Avenir, "Segoe UI", Arial, sans-serif; font-weight: 600; }
      .item { opacity:0 } .first { opacity:1 }
      @media (prefers-reduced-motion: no-preference) {
        .item { animation: phrase 15s linear infinite; }
        .item2 { animation-delay:-10s }
        .item3 { animation-delay:-5s }
      }
      @keyframes phrase {
        0%,28% { opacity:1 } 32%,95% { opacity:0 } 100% { opacity:1 }
      }
    '''
    moon = ''
    if night:
        moon = f'''<mask id="crescent" maskUnits="userSpaceOnUse" x="{cx-cr}" y="{cy-cr}" width="{2*cr}" height="{2*cr}">
            <circle cx="{cx}" cy="{cy}" r="{cr}" fill="white"/>
            <circle cx="{cx+cr*.56}" cy="{cy-cr*.22}" r="{cr*.90}" fill="black"/>
        </mask>'''
        sky = f'<circle cx="{cx}" cy="{cy}" r="{cr}" fill="url(#moonprint)" mask="url(#crescent)"/>'
        star_locs = [(cx-1.22*cr,cy-.64*cr,4),(cx-.66*cr,cy-1.05*cr,2),(cx+.91*cr,cy-.74*cr,5),(cx+1.40*cr,cy+.03*cr,2.8),(cx+.21*cr,cy-.29*cr,3)]
        for x, y, r in star_locs:
            sky += f'<path d="M{x-r} {y}q{r} 0 {r} {-r*1.5}q0 {r*1.5} {r} {r*1.5}q{-r} 0 {-r} {r*1.5}q0 {-r*1.5} {-r} {-r*1.5}Z" fill="var(--sun)"/>'
    else:
        sky = f'<circle cx="{cx}" cy="{cy}" r="{cr}" fill="var(--sun)"/><circle cx="{cx}" cy="{cy}" r="{cr}" fill="url(#halftone)"/>'
        for x, y, s in [(cx-1.31*cr,cy-.50*cr,1),(cx-1.50*cr,cy-.37*cr,.67)]:
            sky += f'<path transform="translate({x:.1f} {y:.1f}) scale({s})" d="M-6 0q4-1 7 3 2-5 7-6" fill="none" stroke="var(--sky)" stroke-width="1.8" stroke-linecap="round"/>'
    rules = '<path d="M26 225H534" stroke="var(--line)"/>' if mobile else '<path d="M44 210H448" stroke="var(--line)"/>'
    phrase_elements = []
    indicator_elements = []
    for index, slogan in enumerate(SLOGANS):
        state = ["first", "item2", "item3"][index]
        opacity = 1 if index == 0 else 0
        phrase_elements.append(
            f'<text opacity="{opacity}" class="slogan item {state}" x="{text_x}" y="{text_y}" '
            f'fill="var(--ink)" font-size="{text_size}">{escape(slogan)}</text>'
        )
        marker = f'x="{dotx + 20 * index}" y="{doty}" width="14" height="3" rx="1.5"'
        indicator_elements.append(
            f'<rect {marker} fill="var(--line)"/>'
            f'<rect opacity="{opacity}" class="item {state}" {marker} fill="var(--mark)"/>'
        )
    phrase = "".join(phrase_elements)
    indicators = "".join(indicator_elements)
    img = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="station-title station-desc">
  <title id="station-title">FHF FM · {'Night' if night else 'Day'} edition</title>
  <desc id="station-desc">A violet analog radio {'beneath a crescent moon with a cat resting on top' if night else 'against a printed golden sun with two birds in flight'}. {escape(' '.join(SLOGANS))}</desc>
  <defs>
    <style>{css}</style>
    {moon}
    <pattern id="grille" width="5.8" height="5" patternUnits="userSpaceOnUse"><circle cx="1.3" cy="1.2" r="1.18" fill="#55465d"/><circle cx="4.2" cy="3.7" r="1.18" fill="#55465d"/></pattern>
    <pattern id="halftone" width="4" height="4" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r=".62" fill="#9f703e" opacity=".51"/></pattern>
    <pattern id="moonprint" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="4" fill="var(--sun)"/><circle cx="1" cy="1" r=".66" fill="var(--paper)" opacity=".6"/></pattern>
  </defs>
  <rect x=".6" y=".6" width="{w-1.2}" height="{h-1.2}" rx="{14 if mobile else 13}" fill="var(--paper)" stroke="var(--line)" stroke-width="1.2"/>
  {sky}
  <g transform="translate({unit_x} {unit_y}) scale({scale})">{receiver(night)}</g>
  <g transform="translate({mast_x} {mast_y})">
     <circle cx="4" cy="-4.5" r="4.5" fill="var(--mark)"/>
     <text class="mono" x="17" y="0" fill="var(--muted)" font-size="{15 if mobile else 13}" font-weight="600" letter-spacing="1.4">fhf¹¹²¹ / PERSONAL RADIO</text>
  </g>
  <g transform="translate({title_x} {title_y}) scale({title_scale})">{station_logo()}</g>
  {rules}
  {phrase}
  {indicators}
</svg>'''
    # Write colors directly into SVG attributes for image viewers without CSS variables.
    for key, value in palette.items():
        img = img.replace(f"var(--{key})", value)
    ET.fromstring(img)
    return img + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    default_dir = Path(__file__).resolve().parent.parent / "assets" / "radio"
    parser.add_argument("--output", type=Path, default=default_dir)
    destination = parser.parse_args().output
    destination.mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        for mobile in (False, True):
            variant = "-mobile" if mobile else ""
            (destination / f"fhf-fm-{theme}{variant}.svg").write_text(
                render_svg(theme, mobile), encoding="utf-8"
            )


if __name__ == "__main__":
    main()
