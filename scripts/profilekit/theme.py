"""Colours for the light and dark versions of every image.

Ink and seal: the profile is printed like a monograph. Data and type share
one ink, a warm near-black on light pages and a cream on dark ones, and a
single seal red stamps what matters.

  ink   #2e2822 / #eadfc8  data (calendar, bars, chips, drawings), the
                           section marks: shades of one ink, no hue
  seal  #c8322b / #e5484d  the one signal colour, used sparingly (the
                           shooter, this month, the current streak,
                           "in progress")

Greys are warm, mixed towards the paper. Every colour passes WCAG contrast
on GitHub's light (#ffffff) and dark (#0d1117) pages: text 4.5:1 or more,
marks 3:1 or more. The seal red and the ink differ in lightness as well as
hue, so they stay apart under protan, deutan and tritan simulation (OKLab
ΔE 18 or more). Charts never rely on colour alone: every bar carries a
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
    primary: str       # the data ink, >= 3:1 on its page
    primary_text: str  # the data ink for small text, >= 4.5:1 on its page
    signal: str        # seal red: the one signal colour, >= 3:1 on its page

    def tint(self, colour: str, amount: float) -> str:
        """Mix `colour` towards this theme's page colour (amount 1 = colour)."""
        return mix(colour, self.page, amount)

    def levels(self) -> list[str]:
        """Contribution cell colours, level 0 (none) to level 4 (most)."""
        return [self.empty] + [self.tint(self.primary, a) for a in (0.35, 0.58, 0.8, 1.0)]


THEMES = {
    # warm black ink (14.6:1) and seal red (5.3:1) on white
    "light": Theme("light", ink="#211c17", muted="#6b6156", mark="#9c9284", rule="#e7e1d7",
                   empty="#f3efe7", page=PAGE["light"],
                   primary="#2e2822", primary_text="#2e2822", signal="#c8322b"),
    # cream ink (14.3:1) and seal red (4.8:1) on GitHub's dark page
    "dark": Theme("dark", ink="#f0e7d6", muted="#a99f8e", mark="#6b6357", rule="#29261f",
                  empty="#1b1a17", page=PAGE["dark"],
                  primary="#eadfc8", primary_text="#eadfc8", signal="#e5484d"),
}


def mix(a: str, b: str, amount: float) -> str:
    """Linear mix of two #rrggbb colours in sRGB; amount 1 returns `a`."""
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    out = [round(x * amount + y * (1 - amount)) for x, y in zip(ca, cb)]
    return "#" + "".join(f"{v:02x}" for v in out)
