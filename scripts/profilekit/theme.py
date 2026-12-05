"""Colours for the light and dark versions of every image.

The two accents are shared by both themes. Each was checked for at least
3:1 contrast against GitHub's light page (#ffffff) and dark page (#0d1117),
and for separation under protan, deutan and tritan colour-vision
simulations (blue-violet vs ochre differ along the blue-yellow axis, which
all three keep). Charts never rely on colour alone: every bar and segment
also carries a text label.
"""

from dataclasses import dataclass

IRIS = "#5b5fe0"      # data: contribution cells, bars
TURMERIC = "#c06a0c"  # highlights: snake, streaks, tags

PAGE = {"light": "#ffffff", "dark": "#0d1117"}


@dataclass(frozen=True)
class Theme:
    name: str
    ink: str     # main text
    muted: str   # secondary text, >= 4.5:1 on its page
    rule: str    # hairlines, chip borders
    empty: str   # empty contribution cells
    page: str

    @property
    def iris(self) -> str:
        return IRIS

    @property
    def turmeric(self) -> str:
        return TURMERIC

    def tint(self, colour: str, amount: float) -> str:
        """Mix `colour` towards this theme's page colour (amount 1 = colour)."""
        return mix(colour, self.page, amount)

    def levels(self) -> list[str]:
        """Contribution cell colours, level 0 (none) to level 4 (most)."""
        return [self.empty] + [self.tint(IRIS, a) for a in (0.35, 0.58, 0.8, 1.0)]


THEMES = {
    "light": Theme("light", ink="#1f2430", muted="#5c6370", rule="#d7dbe1",
                   empty="#ebedf1", page=PAGE["light"]),
    "dark": Theme("dark", ink="#e6e8ec", muted="#8b93a1", rule="#2a303b",
                  empty="#161b24", page=PAGE["dark"]),
}


def mix(a: str, b: str, amount: float) -> str:
    """Linear mix of two #rrggbb colours in sRGB; amount 1 returns `a`."""
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    out = [round(x * amount + y * (1 - amount)) for x, y in zip(ca, cb)]
    return "#" + "".join(f"{v:02x}" for v in out)
