import shutil
from xml.etree import ElementTree

import pytest

from profilekit import config
from profilekit.layout import SIZES
from profilekit.sections import projects
from profilekit.sections.project_art import ARTS
from profilekit.theme import THEMES

INFO = {"url": "https://github.com/x/y", "language": "Python", "stars": 3}


@pytest.mark.parametrize("art", [*ARTS, None])
def test_every_art_renders_valid_svg_in_every_size_and_theme(art):
    p = {"repo": "y", "name": "Y", "blurb": "Does a thing.", "art": art}
    for size in SIZES:
        for theme in THEMES.values():
            svg = projects.draw(p, INFO, [p], size, theme)
            root = ElementTree.fromstring(svg)
            assert "prefers-reduced-motion" in svg
            assert float(root.get("height")) > 0


def test_cards_share_one_height_whatever_the_art():
    ps = [{"repo": k, "name": k, "blurb": "Short.", "art": k} for k in ARTS]
    heights = {ElementTree.fromstring(projects.draw(p, INFO, ps, "wide", THEMES["light"])).get("height")
               for p in ps}
    assert len(heights) == 1


def test_unknown_art_is_rejected(tmp_path):
    for name in ("profile.yml", "stack.yml"):
        shutil.copy(config.ROOT / name, tmp_path / name)
    (tmp_path / "projects.yml").write_text("- repo: a\n  blurb: b\n  art: lasers\n")
    with pytest.raises(ValueError, match="art must be one of"):
        config.load(tmp_path)
