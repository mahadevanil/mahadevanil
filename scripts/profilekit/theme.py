"""Colours for the light and dark versions of every image.

Neon on near-black: one lime accent and one cyan, with neutral greys. The
same lime and cyan run through my portfolio site (content/design-tokens.json
there), so the two read as one design.

  lime  #c6ff4d  data (calendar, bars, chips, drawings), the section marks
  cyan  #4dd9ff  the one signal colour, used sparingly (the snake, this
                 month, the current streak, "in progress")

Dark mode uses lime and cyan as they are. Neither can be read on white, so
light mode keeps their hues and darkens them in OKLCH lightness: lime to a
deep green, cyan to a sea blue. Every colour passes WCAG contrast on
GitHub's light (#ffffff) and dark (#0d1117) pages: text 4.5:1 or more,
marks 3:1 or more. Lime and cyan differ in hue and lightness, so they stay
apart under protan, deutan and tritan simulation (OKLab ΔE 14 or more).
Greys are neutral. Charts never rely on colour alone: every bar carries a
label.

Images have no background: they sit on GitHub's own page colour. `page`
is that colour, used for cut-outs and halos.
"""

from dataclasses import dataclass

PAGE = {"light": "#ffffff", "dark": "#0d1117"}


@dataclass(frozen=True)
class Theme:
    name: str
    ink: str     # headings and main text
    muted: str   # secondary text, >= 4.5:1 on its page
    mark: str    # quiet graphics: inactive bars, ticks
    rule: str    # hairlines, chip borders
    empty: str   # empty cells and tracks
    page: str
    primary: str       # lime: data, >= 3:1 on its page
    primary_text: str  # lime for small text, >= 4.5:1 on its page
    signal: str        # cyan: the one signal colour, >= 3:1 on its page

    def tint(self, colour: str, amount: float) -> str:
        """Mix `colour` towards this theme's page colour (amount 1 = colour)."""
        return mix(colour, self.page, amount)

    def levels(self) -> list[str]:
        """Contribution cell colours, level 0 (none) to level 4 (most)."""
        return [self.empty] + [self.tint(self.primary, a) for a in (0.35, 0.58, 0.8, 1.0)]


THEMES = {
    # lime L.50 (5.8:1) and cyan L.62 (3.5:1), darkened from the dark-mode values
    "light": Theme("light", ink="#121212", muted="#5c5c5c", mark="#8f8f8f", rule="#e3e3e3",
                   empty="#f1f2f0", page=PAGE["light"],
                   primary="#526f04", primary_text="#526f04", signal="#0195b4"),
    # lime #c6ff4d (16:1) and cyan #4dd9ff (11:1), as they are
    "dark": Theme("dark", ink="#f5f5f5", muted="#a3a3a3", mark="#5e5e5e", rule="#262626",
                  empty="#161816", page=PAGE["dark"],
                  primary="#c6ff4d", primary_text="#c6ff4d", signal="#4dd9ff"),
}


def mix(a: str, b: str, amount: float) -> str:
    """Linear mix of two #rrggbb colours in sRGB; amount 1 returns `a`."""
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    out = [round(x * amount + y * (1 - amount)) for x, y in zip(ca, cb)]
    return "#" + "".join(f"{v:02x}" for v in out)
