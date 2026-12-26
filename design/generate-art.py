"""Build standalone profile SVGs. See design/README.md for the inputs."""
import argparse
from html import escape
from pathlib import Path
from xml.etree import ElementTree

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
parser = argparse.ArgumentParser()
parser.add_argument("--font", type=Path, required=True)
parser.add_argument("--icons", type=Path, required=True)
args = parser.parse_args()
fonts = {w: instantiateVariableFont(TTFont(args.font), {"wght": w}) for w in (520, 660, 780)}


def label(value, x, y, size, color, weight=660, tracking=-0.035, center=False):
    font = fonts[weight]
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    em = font["head"].unitsPerEm
    scale = size / em
    offset, paths = 0, []
    for char in value:
        glyph = glyphs[cmap[ord(char)]]
        pen = SVGPathPen(glyphs)
        glyph.draw(pen)
        if pen.getCommands():
            paths.append(f'<path transform="translate({offset})" d="{pen.getCommands()}"/>')
        offset += glyph.width + round(tracking * em)
    if center:
        x -= (offset - round(tracking * em)) * scale / 2
    return (f'<g fill="{color}" transform="translate({x:.2f} {y}) scale({scale} {-scale})">'
            + "".join(paths) + "</g>")


def save(name, height, title, body, style=""):
    css = ("<style>" + style + "\n@media (prefers-reduced-motion: reduce){"
           "*{animation:none!important}}</style>") if style else ""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" '
           f'viewBox="0 0 1200 {height}" role="img" aria-labelledby="title">\n'
           f'<title id="title">{escape(title)}</title>\n{css}\n{body}\n</svg>\n')
    ElementTree.fromstring(svg)
    (ASSETS / f"{name}.svg").write_text(svg, encoding="utf-8")


STACK_TITLE = "Rust · C# · Swift · TypeScript · React · PostgreSQL"


def stack(theme, compact=False):
    dark = theme == "dark"
    ink = "#f2f4fa" if dark else "#181b22"
    tools = [
        ("Rust", "rust", ink),
        ("C#", "csharp", "#bd92ff" if dark else "#6927bb"),
        ("Swift", "swift", "#ff744a" if dark else "#e04413"),
        ("TypeScript", "typescript", "#60aaff" if dark else "#2664b2"),
        ("React", "react", "#61dafb" if dark else "#057798"),
        ("PostgreSQL", "postgresql", "#8ab6eb" if dark else "#336791"),
    ]
    parts = []
    for i, (name, slug, color) in enumerate(tools):
        cx = (i % 3 if compact else i) * 200 + 100
        icon = ElementTree.parse(args.icons / f"{slug}.svg")
        path = icon.find("{http://www.w3.org/2000/svg}path").get("d")
        if compact:
            parts.append(f'<g transform="translate(0 {296*(i//3)}) scale(2)">')
        parts.append(f'<path fill="{color}" transform="translate({cx-33} 16) scale(2.75)" d="{path}"/>')
        parts.append(label(name, cx, 126, 30, ink, center=True))
        if compact:
            parts.append("</g>")
    return "\n".join(parts)


# GitHub rewrites color-scheme queries for an explicit profile theme.
# Keep the narrow media query independent and paint a matching background.
def mobile_stack():
    css = ".night{display:none}@media(prefers-color-scheme:dark){.day{display:none}.night{display:inline}}"
    groups = []
    for cls, theme, bg in (("day", "light", "#f6f8fa"), ("night", "dark", "#10151c")):
        groups.append(f'<g class="{cls}"><rect width="1200" height="632" rx="36" fill="{bg}"/>'
                      f'<g transform="translate(0 20)">{stack(theme, compact=True)}</g></g>')
    save("stack-mobile", 632, STACK_TITLE, "\n".join(groups), css)


MOTION = """
.lid{animation:lift 6s ease-in-out infinite}
.base{animation:drop 6s ease-in-out infinite}
.trace{stroke-dasharray:110 1019;animation:flow 4s linear infinite}
@keyframes lift{0%,100%{transform:translateY(0)}45%,60%{transform:translateY(49px)}}
@keyframes drop{0%,100%{transform:translateY(0)}45%,60%{transform:translateY(-49px)}}
@keyframes flow{to{stroke-dashoffset:-1129}}
"""


def gradient(name, colors):
    stops = "".join(f'<stop offset="{i/(len(colors)-1):.2f}" stop-color="#{color}"/>'
                    for i, color in enumerate(colors))
    return f'<linearGradient id="{name}" x2="1" y2=".6">{stops}</linearGradient>'


def plate(y, layer, face, edge, rim, content):
    # Extrude the rounded square along screen Y before adding the inlay.
    shape = '<rect x="-158" y="-158" width="316" height="316" rx="38"'
    plane = 'matrix(0.77 .39 -.77 .39 0 0)'
    sides = "".join(f'<g transform="translate(0 {offset}) {plane}">{shape} fill="url(#{edge})"/></g>'
                    for offset in range(18, 0, -2))
    return (f'<g transform="translate(911 {y})"><g class="{layer}">{sides}'
            f'<g transform="{plane}">{shape} fill="url(#{face})" stroke="{rim}" stroke-width="2"/>'
            f'{content}</g></g></g>')


def hero(theme, tr):
    dark = theme == "dark"
    bg, ink = ("#101115", "#fafafa") if dark else ("#eff2f8", "#121318")
    blue = "#397bff" if dark else "#155afa"
    tagline = "Ürün tasarımı ve yazılım" if tr else "Product design & engineering"
    wordmark = (HERE / "piklo.svg").read_text().split("<g ", 1)[1].split("</svg>")[0]
    wordmark = ("<g " + wordmark).replace("currentColor", ink).replace("#155afa", blue)
    body = '<defs>' + gradient("glaze", ["599bff", "115dff", "1747ed", "0326bd"])
    body += gradient("edge", ["071568", "0033cd", "6aabff", "103bd4", "071664"])
    body += gradient("alloy", ["f6f8ff", "a5bcdb", "f8fbff"])
    body += gradient("steel", ["576780", "acc0de", "ffffff", "647691", "374864"])
    body += gradient("graphite", ["111a2b", "526280", "202937", "0b1018"])
    body += gradient("carbon", ["080c12", "364565", "95aace", "1c2432", "000307"]) + "</defs>"
    body += f'<rect width="1200" height="520" rx="28" fill="{bg}"/>'
    body += f'<g transform="translate(65 75) scale(.215)">{wordmark}</g>'
    body += label("STUDIO", 110, 274, 37, ink, 660, 1.25)
    body += label(tagline, 65, 403, 37, ink, 520)
    trace = ('<rect class="trace" x="-145" y="-145" width="290" height="290" '
             'rx="29" fill="none" stroke="#c9efff" stroke-width="4" pathLength="1129"/>')
    body += plate(366, "base", "graphite", "carbon", "#8291ac", trace)
    body += plate(250, "middle", "alloy", "steel", "#ffffff", "")
    emblem = (HERE / "p.svg").read_text().split(' d="', 1)[1].split('"')[0]
    stamp = ('<g transform="translate(-74 -128) scale(.026 -.026) translate(0 -9250)">'
             f'<path fill="#082da9" transform="translate(170 170)" d="{emblem}"/>'
             f'<path fill="#ffffff" d="{emblem}"/></g>')
    body += plate(134, "lid", "glaze", "edge", "#9ec8ff", trace + stamp)
    save("studio-" + theme + ("-tr" if tr else ""), 520, "Piklo Studio — " + tagline, body, MOTION)


mobile_stack()
for theme in ("dark", "light"):
    save(f"stack-{theme}", 148, STACK_TITLE, stack(theme))
    for tr in (False, True):
        hero(theme, tr)
