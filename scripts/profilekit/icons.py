"""Small hand-drawn icons, each in a 20x20 box. Drawn for this README."""

import math

from .svg import num


def _stroke(d: str, colour: str, width: float = 1.6) -> str:
    return (f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def _tile(accent: str) -> str:
    return f'<rect x="1.5" y="1.5" width="17" height="17" rx="4" fill="{accent}"/>'


def linkedin(accent: str, page: str) -> str:
    return (_tile(accent) + f'<circle cx="6.4" cy="6.4" r="1.4" fill="{page}"/>'
            f'<rect x="5.2" y="8.6" width="2.4" height="6.9" rx=".4" fill="{page}"/>'
            f'<path d="M9.4 8.6h2.3v1c.5-.8 1.4-1.2 2.4-1.2 1.8 0 2.7 1.1 2.7 3.1v4H14.4v-3.5'
            f'c0-1-.3-1.6-1.2-1.6s-1.4.6-1.4 1.6v3.5H9.4z" fill="{page}"/>')


def email(accent: str, page: str) -> str:
    return (_stroke("M3.5 5h13a1 1 0 0 1 1 1v8a1 1 0 0 1-1 1h-13a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1z",
                    accent) + _stroke("M3 5.8l7 5.4 7-5.4", accent))


def kaggle(accent: str, page: str) -> str:
    return _tile(accent) + _stroke("M7.5 5v10M7.5 11l5.3-5.6M9.4 9.2l3.8 5.8", page, 1.9)


def medium(accent: str, page: str) -> str:
    return (f'<circle cx="6.6" cy="10" r="4.6" fill="{accent}"/>'
            f'<ellipse cx="14" cy="10" rx="2.3" ry="4.3" fill="{accent}"/>'
            f'<ellipse cx="18" cy="10" rx="1" ry="3.9" fill="{accent}"/>')


def stackoverflow(accent: str, page: str) -> str:
    return (_stroke("M4 12v5h12v-5", accent) +
            _stroke("M7 14.6h6M7.2 12.1l5.9 1.1M8 9.4l5.4 2.6M9.7 6.9l4.6 3.9M12 4.6l3.4 5", accent))


def resume(accent: str, page: str) -> str:
    return (_stroke("M5 3h7l4 4v10a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1z", accent) +
            _stroke("M12 3v4h4M7 10h6M7 13h6M7 16h3.5", accent, 1.4))


def website(accent: str, page: str) -> str:
    return (_stroke("M10 2.8a7.2 7.2 0 1 0 0 14.4a7.2 7.2 0 1 0 0-14.4z", accent) +
            _stroke("M10 2.8c-2.3 2-3.3 4.4-3.3 7.2s1 5.2 3.3 7.2c2.3-2 3.3-4.4 3.3-7.2s-1-5.2-3.3-7.2z"
                    "M3.2 7.6h13.6M3.2 12.4h13.6", accent, 1.3))


ICONS = {"website": website, "linkedin": linkedin, "email": email, "kaggle": kaggle,
         "medium": medium, "stackoverflow": stackoverflow, "resume": resume}


def arrow(colour: str) -> str:
    """An up-right 'opens elsewhere' arrow."""
    return _stroke("M6.5 13.5l7-7M8.5 6.5h5v5", colour, 1.5)


def repo(colour: str) -> str:
    return _stroke("M5 4.2a1.2 1.2 0 0 1 1.2-1.2H16v12.5H6.4A1.4 1.4 0 0 0 5 16.9z"
                   "M5 16.9A1.4 1.4 0 0 0 6.4 18.3H16v-2.8M8.2 6.5h4.6", colour, 1.5)


def star_path(cx: float, cy: float, r: float) -> str:
    """Five-pointed star centred on (cx, cy) with outer radius r."""
    pts = []
    for i in range(10):
        rad = r if i % 2 == 0 else r * 0.45
        a = -math.pi / 2 + i * math.pi / 5
        pts.append(f"{num(cx + rad * math.cos(a))} {num(cy + rad * math.sin(a))}")
    return "M" + "L".join(pts) + "z"


def place(markup: str, x: float, y: float, scale: float = 1.0) -> str:
    s = f" scale({num(scale)})" if scale != 1 else ""
    return f'<g transform="translate({num(x)} {num(y)}){s}">{markup}</g>'
