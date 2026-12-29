"""Text as embedded glyph outlines, kerned.

GitHub serves repository files with `Content-Security-Policy: default-src
'none'`, which blocks @font-face data URIs inside an SVG. So instead of a
font file, each SVG carries the subset of glyphs it uses as <path>s in
<defs>, and text is a row of <use> references to them. The text then looks
the same in every browser and nothing external is loaded.

Spacing comes from the font itself: each pair of glyphs is kerned with the
font's own GPOS kerning (so "Wa" or "To" in a large heading closes up the
way the type designer drew it), and figures can be set tabular, from its
`tnum` substitutions, so numbers in a row line up.

Fonts: Space Grotesk and JetBrains Mono, the same faces as my portfolio
site, SIL Open Font License 1.1 (see assets/fonts/OFL-*.txt).
"""

from functools import lru_cache
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

FONT_DIR = Path(__file__).resolve().parents[2] / "assets" / "fonts"

# face key -> (file, weight). The key's first letter prefixes glyph ids.
FACES = {
    "text": ("SpaceGrotesk[wght].ttf", 400),
    "bold": ("SpaceGrotesk[wght].ttf", 600),
    "display": ("SpaceGrotesk[wght].ttf", 700),
    "mono": ("JetBrainsMono[wght].ttf", 500),
}


STAND_INS = {"\u03bc": "\u00b5"}   # Greek mu -> micro sign


def _num(v: float) -> str:
    return str(int(v)) if float(v).is_integer() else f"{v:.1f}"


def _lookups(table, tag: str) -> list:
    """Subtable lists of every lookup a feature uses, in lookup order."""
    if table is None or not table.table.FeatureList:
        return []
    t = table.table
    indexes = sorted({i for fr in t.FeatureList.FeatureRecord if fr.FeatureTag == tag
                      for i in fr.Feature.LookupListIndex})
    out = []
    for i in indexes:
        subtables = []
        for st in t.LookupList.Lookup[i].SubTable:
            subtables.append(getattr(st, "ExtSubTable", st))  # unwrap extension lookups
        out.append(subtables)
    return out


class _Pairs:
    """One kerning subtable, with its coverage indexed for quick lookups."""

    def __init__(self, st):
        self.st = st
        self.cover = {g: i for i, g in enumerate(st.Coverage.glyphs)}
        if st.Format == 1:
            self.pairs = [{r.SecondGlyph: r.Value1 for r in ps.PairValueRecord} for ps in st.PairSet]

    def value(self, left: str, right: str) -> int | None:
        """X advance adjustment, or None when this subtable does not apply."""
        i = self.cover.get(left)
        if i is None:
            return None
        st = self.st
        if st.Format == 1:
            if right not in self.pairs[i]:
                return None    # not this subtable's pair: the next one may have it
            v = self.pairs[i][right]
        else:  # class-based: a covered first glyph always matches, even at zero
            c1 = st.ClassDef1.classDefs.get(left, 0)
            c2 = st.ClassDef2.classDefs.get(right, 0)
            v = st.Class1Record[c1].Class2Record[c2].Value1
        return int(getattr(v, "XAdvance", 0) or 0) if v is not None else 0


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
        gpos = font["GPOS"] if "GPOS" in font else None
        gsub = font["GSUB"] if "GSUB" in font else None
        self._kern = [[_Pairs(st) for st in lookup
                       if type(st).__name__ == "PairPos" and st.Format in (1, 2)]
                      for lookup in _lookups(gpos, "kern")]
        self._kern_cache: dict[tuple[str, str], int] = {}
        self._tnum: dict[str, str] = {}
        for lookup in _lookups(gsub, "tnum"):
            for st in lookup:
                if hasattr(st, "mapping"):
                    self._tnum.update(st.mapping)

    def glyph(self, ch: str) -> str:
        """Glyph name for a character; unknown characters draw as '?'.
        A look-alike stands in where the font lacks a character (Space
        Grotesk has the micro sign but not the Greek mu)."""
        for c in (ch, STAND_INS.get(ch, ch)):
            if ord(c) in self.cmap:
                return self.cmap[ord(c)]
        return self.cmap[ord("?")]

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

    def kern(self, left: str, right: str) -> int:
        """The font's kerning between two glyphs, in font units."""
        key = (left, right)
        if key not in self._kern_cache:
            total = 0
            for lookup in self._kern:   # each lookup applies on its own; values add
                for sub in lookup:
                    v = sub.value(left, right)
                    if v is not None:
                        total += v
                        break
            self._kern_cache[key] = total
        return self._kern_cache[key]

    def shape(self, text: str, tracking: float = 0.0,
              tabular: bool = False) -> tuple[list[tuple[str, float]], float]:
        """Glyph names with their pen x, and the total advance, in font units.

        Tracking is extra space between glyphs, in em.
        """
        names = [self.glyph(c) for c in text]
        if tabular:
            names = [self._tnum.get(n, n) for n in names]
        out, pen = [], 0.0
        track = tracking * self.upm
        for i, name in enumerate(names):
            if i:
                pen += self.kern(names[i - 1], name) + track
            out.append((name, pen))
            pen += self.advance(name)
        return out, pen

    def width(self, text: str, size: float, tracking: float = 0.0, tabular: bool = False) -> float:
        """Rendered width in px."""
        return self.shape(text, tracking, tabular)[1] * size / self.upm


@lru_cache(maxsize=None)
def face(key: str) -> Face:
    return Face(key)


def measure(text: str, size: float, face_key: str = "text", tracking: float = 0.0,
            tabular: bool = False) -> float:
    return face(face_key).width(text, size, tracking, tabular)
