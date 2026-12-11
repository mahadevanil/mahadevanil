"""Colours for the light and dark versions of every image.

The palette is drawn from traditional Chinese colours (中国传统色):

  墨  ink        a blue-black ink, not pure black: headings, names, text
  青花 cobalt     the blue of blue-and-white porcelain: data (calendar,
                 bars, chips, drawings), and the section marks
  藤黄 gamboge    the painter's gold: the one signal colour, used sparingly
                 (the snake, this month, the current streak, "in progress")
  月白 moon white the pale blue-white of empty cells and panels

Each colour is set per page from an OKLCH value, so the hues match across
light and dark and every one passes WCAG contrast on GitHub's light
(#ffffff) and dark (#0d1117) pages: text 4.5:1 or more, marks 3:1 or more.
Cobalt and gold differ in hue and in lightness, so they stay apart under
protan, deutan and tritan simulation (OKLab ΔE 23 or more). Greys lean
towards the cobalt. Charts never rely on colour alone: every bar carries a
label.

Images have no background: they sit on GitHub's own page colour. `page`
is that colour, used for cut-outs and halos.
"""

from dataclasses import dataclass

PAGE = {"light": "#ffffff", "dark": "#0d1117"}


@dataclass(frozen=True)
class Theme:
    name: str
    ink: str     # 墨: headings and main text
    muted: str   # secondary text, >= 4.5:1 on its page
    mark: str    # quiet graphics: inactive bars, ticks
    rule: str    # hairlines, chip borders
    empty: str   # 月白: empty cells and tracks
    page: str
    primary: str       # 青花 cobalt: data, >= 3:1 on its page
    primary_text: str  # cobalt for small text, >= 4.5:1 on its page
    signal: str        # 藤黄 gold: the one signal colour, >= 3:1 on its page

    def tint(self, colour: str, amount: float) -> str:
        """Mix `colour` towards this theme's page colour (amount 1 = colour)."""
        return mix(colour, self.page, amount)

    def levels(self) -> list[str]:
        """Contribution cell colours, level 0 (none) to level 4 (most)."""
        return [self.empty] + [self.tint(self.primary, a) for a in (0.35, 0.58, 0.8, 1.0)]


THEMES = {
    # OKLCH: ink L.215 C.025, cobalt L.49 C.145 h257, gold L.67 C.14 h79
    "light": Theme("light", ink="#121a25", muted="#58616f", mark="#8c94a0", rule="#dfe3ea",
                   empty="#eff3f9", page=PAGE["light"],
                   primary="#205eb0", primary_text="#205eb0", signal="#c38900"),
    # OKLCH: cobalt L.646 C.13 h257, text L.775, gold L.70 C.14 h79
    "dark": Theme("dark", ink="#e8edf5", muted="#a2acb9", mark="#697484", rule="#273140",
                  empty="#151c26", page=PAGE["dark"],
                  primary="#578fdb", primary_text="#91b8ef", signal="#cc9218"),
}


def mix(a: str, b: str, amount: float) -> str:
    """Linear mix of two #rrggbb colours in sRGB; amount 1 returns `a`."""
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    out = [round(x * amount + y * (1 - amount)) for x, y in zip(ca, cb)]
    return "#" + "".join(f"{v:02x}" for v in out)
