"""Colours for the light and dark versions of every image.

The palette is a car's instrument cluster at night, which fits the work
this profile is about (automotive ML, CAN bus, edge hardware):

  ink     the night-indigo of the cluster: headings, names, rules
  iris    the blue of the high-beam tell-tale: data (calendar, bars, tiers)
  amber   the caution tell-tale: the one signal colour, used sparingly
          (the snake, the current streak, this month, "in progress")

Greys lean towards the ink. Both accents pass a colour-vision check against
GitHub's light (#ffffff) and dark (#0d1117) pages: 3:1 or more against each,
and well apart under protan, deutan and tritan simulation (blue against
amber differ along the blue-yellow axis, which all three keep). Amber is
3.0:1 on white, so it marks shapes and large type; small text stays in ink
and grey. Charts never rely on colour alone: every bar carries a label.

Images have no background: they sit on GitHub's own page colour. `page`
is that colour, used for cut-outs and halos.
"""

from dataclasses import dataclass

IRIS = "#5b5fe0"      # high-beam blue: data
AMBER = "#e07a10"     # caution amber: the signal
TURMERIC = AMBER      # older name, kept for the repo art scripts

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
    iris_text: str   # iris for small text, >= 4.5:1 on its page

    @property
    def iris(self) -> str:
        return IRIS

    @property
    def amber(self) -> str:
        return AMBER

    @property
    def turmeric(self) -> str:
        return AMBER

    def tint(self, colour: str, amount: float) -> str:
        """Mix `colour` towards this theme's page colour (amount 1 = colour)."""
        return mix(colour, self.page, amount)

    def levels(self) -> list[str]:
        """Contribution cell colours, level 0 (none) to level 4 (most)."""
        return [self.empty] + [self.tint(IRIS, a) for a in (0.35, 0.58, 0.8, 1.0)]


THEMES = {
    "light": Theme("light", ink="#17163d", muted="#5a5c78", mark="#8e90aa", rule="#dddeea",
                   empty="#eeeff6", page=PAGE["light"], iris_text="#4f53d6"),
    "dark": Theme("dark", ink="#eeeffa", muted="#a6a9c2", mark="#6f7294", rule="#2b2e45",
                  empty="#191c2c", page=PAGE["dark"], iris_text="#9295f3"),
}


def mix(a: str, b: str, amount: float) -> str:
    """Linear mix of two #rrggbb colours in sRGB; amount 1 returns `a`."""
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    out = [round(x * amount + y * (1 - amount)) for x, y in zip(ca, cb)]
    return "#" + "".join(f"{v:02x}" for v in out)
