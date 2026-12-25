"""Colours for the light and dark versions of every image.

The accents come from Sanzo Wada's A Dictionary of Color Combinations
(配色総鑑, 1933), combination No. 333: Blue, Burnt Sienna, Cobalt Green and
Lemon Yellow. My portfolio site uses the same combination and the same
values (content/design-tokens.json there), so the two read as one design.

  Blue          #006eb8  data (calendar, bars, chips, drawings), the
                         section marks
  Burnt Sienna  #ae5224  the one signal colour, used sparingly (the snake,
                         this month, the current streak, "in progress")
  Cobalt Green  #96d1aa  and Lemon Yellow: the site's third and fourth
                         accents; the README needs only two

Light mode uses the book's Blue and Burnt Sienna exactly. On the dark page
they keep the book's hue and chroma and are raised in OKLCH lightness, so
every colour passes WCAG contrast on GitHub's light (#ffffff) and dark
(#0d1117) pages: text 4.5:1 or more, marks 3:1 or more. Blue and sienna
stay apart under protan, deutan and tritan simulation (OKLab ΔE 21 or
more). Greys lean towards the blue, and the ink is a blue-black, not pure
black. Charts never rely on colour alone: every bar carries a label.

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
    primary: str       # Wada Blue: data, >= 3:1 on its page
    primary_text: str  # Blue for small text, >= 4.5:1 on its page
    signal: str        # Wada Burnt Sienna: the one signal colour, >= 3:1 on its page

    def tint(self, colour: str, amount: float) -> str:
        """Mix `colour` towards this theme's page colour (amount 1 = colour)."""
        return mix(colour, self.page, amount)

    def levels(self) -> list[str]:
        """Contribution cell colours, level 0 (none) to level 4 (most)."""
        return [self.empty] + [self.tint(self.primary, a) for a in (0.35, 0.58, 0.8, 1.0)]


THEMES = {
    # Wada No. 333 as printed: Blue #006eb8 (5.35:1), Burnt Sienna #ae5224 (5.21:1)
    "light": Theme("light", ink="#121a25", muted="#58616f", mark="#8c94a0", rule="#dfe3ea",
                   empty="#eff3f9", page=PAGE["light"],
                   primary="#006eb8", primary_text="#006eb8", signal="#ae5224"),
    # the same hues lifted: Blue L.66 (6.1:1), text L.76 (8.9:1), sienna L.66 (5.8:1)
    "dark": Theme("dark", ink="#e8edf5", muted="#a2acb9", mark="#697484", rule="#273140",
                  empty="#151c26", page=PAGE["dark"],
                  primary="#3f97e5", primary_text="#6bb7ff", signal="#d47548"),
}


def mix(a: str, b: str, amount: float) -> str:
    """Linear mix of two #rrggbb colours in sRGB; amount 1 returns `a`."""
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    out = [round(x * amount + y * (1 - amount)) for x, y in zip(ca, cb)]
    return "#" + "".join(f"{v:02x}" for v in out)
