"""Text as embedded glyph outlines.

GitHub serves repository files with `Content-Security-Policy: default-src
'none'`, which blocks @font-face data URIs inside an SVG. So instead of a
font file, each SVG carries the subset of glyphs it uses as <path>s in
<defs>, and text is a row of <use> references to them. The text then looks
the same in every browser and nothing external is loaded.

Fonts: Atkinson Hyperlegible Next and Atkinson Hyperlegible Mono, SIL Open
Font License 1.1 (see assets/fonts/OFL-*.txt).
"""

from functools import lru_cache
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

FONT_DIR = Path(__file__).resolve().parents[2] / "assets" / "fonts"

# face key -> (file, weight). The key's first letter prefixes glyph ids.
FACES = {
    "text": ("AtkinsonHyperlegibleNext[wght].ttf", 400),
    "bold": ("AtkinsonHyperlegibleNext[wght].ttf", 700),
    "display": ("AtkinsonHyperlegibleNext[wght].ttf", 800),
    "mono": ("AtkinsonHyperlegibleMono[wght].ttf", 500),
}


def _num(v: float) -> str:
    return str(int(v)) if float(v).is_integer() else f"{v:.1f}"


class Face:
    def __init__(self, key: str):
        filename, weight = FACES[key]
        font = instancer.instantiateVariableFont(TTFont(FONT_DIR / filename), {"wght": weight})
        self.key = key
        self.upm = font["head"].unitsPerEm
        self.cmap = font.getBestCmap()
        self.hmtx = font["hmtx"]
        self.glyphs = font.getGlyphSet()
        self.order = {name: i for i, name in enumerate(font.getGlyphOrder())}
        self._paths: dict[str, str] = {}

    def glyph(self, ch: str) -> str:
        """Glyph name for a character; unknown characters draw as '?'."""
        return self.cmap.get(ord(ch)) or self.cmap[ord("?")]

    def advance(self, name: str) -> int:
        return self.hmtx[name][0]

    def glyph_id(self, name: str) -> str:
        return f"{self.key[0]}{self.order[name]}"

    def path(self, name: str) -> str:
        if name not in self._paths:
            pen = SVGPathPen(self.glyphs, ntos=_num)
            self.glyphs[name].draw(pen)
            self._paths[name] = pen.getCommands()
        return self._paths[name]

    def width(self, text: str, size: float, tracking: float = 0.0) -> float:
        """Rendered width in px. Tracking is extra space per glyph, in em."""
        units = sum(self.advance(self.glyph(c)) for c in text)
        units += tracking * self.upm * max(len(text) - 1, 0)
        return units * size / self.upm


@lru_cache(maxsize=None)
def face(key: str) -> Face:
    return Face(key)


def measure(text: str, size: float, face_key: str = "text", tracking: float = 0.0) -> float:
    return face(face_key).width(text, size, tracking)
