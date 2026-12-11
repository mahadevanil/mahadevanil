"""A small SVG builder that tracks which glyphs each image uses."""

from xml.etree import ElementTree
from xml.sax.saxutils import escape

from .glyphs import face


def num(v: float) -> str:
    """Compact number for SVG attributes: 12, 12.5, 12.25."""
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


class Canvas:
    def __init__(self, width: float, height: float = 0):
        self.width = width
        self.height = height
        self.shown = 0.0   # width to show the image at, if not its own width
        self.parts: list[str] = []
        self.css: list[str] = []
        self.used: dict[str, set[str]] = {}

    def add(self, markup: str) -> None:
        self.parts.append(markup)

    def style(self, css: str) -> None:
        self.css.append(css)

    def rect(self, x, y, w, h, fill, r=0, extra="") -> None:
        rr = f' rx="{num(r)}"' if r else ""
        self.add(f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}"'
                 f'{rr} fill="{fill}"{extra}/>')

    def line(self, x1, y1, x2, y2, stroke, width=1) -> None:
        self.add(f'<path d="M{num(x1)} {num(y1)}L{num(x2)} {num(y2)}" stroke="{stroke}" '
                 f'stroke-width="{num(width)}"/>')

    def text(self, x: float, y: float, s: str, size: float, fill: str,
             face_key: str = "text", anchor: str = "start", tracking: float = 0.0,
             extra: str = "", tabular: bool = False) -> float:
        """Draw kerned text with its baseline at y. Returns the drawn width in px."""
        f = face(face_key)
        glyphs, advance = f.shape(s, tracking, tabular)
        scale = size / f.upm
        width = advance * scale
        if anchor == "middle":
            x -= width / 2
        elif anchor == "end":
            x -= width
        used = self.used.setdefault(face_key, set())
        uses = []
        for name, pen in glyphs:
            if f.path(name):  # spaces have no outline, only an advance
                used.add(name)
                at = f' x="{num(round(pen))}"' if pen else ""
                uses.append(f'<use href="#{f.glyph_id(name)}"{at}/>')
        self.add(f'<g transform="translate({num(x)} {num(y)}) scale({_scale(scale)} -{_scale(scale)})" fill="{fill}"{extra}>{"".join(uses)}</g>')
        return width

    def render(self, title: str) -> str:
        defs = []
        for key in sorted(self.used):
            f = face(key)
            for name in sorted(self.used[key], key=lambda n: f.order[n]):
                defs.append(f'<path id="{f.glyph_id(name)}" d="{f.path(name)}"/>')
        css = f"<style>{''.join(self.css)}</style>" if self.css else ""
        shown = self.shown or self.width   # README images shrink to the column, never grow past this
        doc = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{num(shown)}" '
            f'height="{num(shown / self.width * self.height)}" '
            f'viewBox="0 0 {num(self.width)} {num(self.height)}" '
            f'role="img" aria-label="{escape(title, {chr(34): "&quot;"})}">'
            f"<title>{escape(title)}</title>{css}<defs>{''.join(defs)}</defs>"
            f"{''.join(self.parts)}</svg>\n"
        )
        ElementTree.fromstring(doc)  # refuse to hand back malformed XML
        return doc


def _scale(s: float) -> str:
    return f"{s:.5f}".rstrip("0").rstrip(".")
