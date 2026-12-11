"""Pure functions over fetched data. No I/O here, so all of it is tested."""

import json
from collections import defaultdict
from datetime import date

Day = tuple[str, int]  # ("2026-12-05", contribution count)

# GitHub counts the generated desktop and mobile runners of a Flutter app
# (windows/, linux/, macos/, ios/, android/) as code in these languages.
FLUTTER_SCAFFOLD = {"C++", "C", "CMake", "Swift", "Kotlin", "Objective-C", "Java", "Ruby"}

NOTEBOOK = "Jupyter Notebook"

_KERNEL_LANGUAGES = {"python": "Python", "python3": "Python", "r": "R", "julia": "Julia",
                     "scala": "Scala", "c++": "C++", "javascript": "JavaScript"}


def streaks(days: list[Day]) -> tuple[int, int]:
    """(longest, current) runs of consecutive days with contributions.

    `days` is in date order and ends today. A current streak survives a
    quiet today, since the day is not over yet: it then ends yesterday.
    """
    longest = run = 0
    for _, count in days:
        run = run + 1 if count > 0 else 0
        longest = max(longest, run)
    counts = [c for _, c in days]
    if counts and counts[-1] == 0:
        counts = counts[:-1]
    current = 0
    for count in reversed(counts):
        if count == 0:
            break
        current += 1
    return longest, current


def streak_spans(days: list[Day]) -> dict:
    """Longest and current streaks with their dates, and the active days.

    {"longest": (n, first, last), "current": (n, first), "active": days with
    any contribution}. Dates are ISO strings, None when the streak is 0. On a
    tie the more recent longest streak wins. As in `streaks`, a quiet today
    does not end the current streak.
    """
    best, run, start = (0, None, None), 0, None
    for d, count in days:
        if count > 0:
            run, start = run + 1, (start if run else d)
            if run >= best[0]:
                best = (run, start, d)
        else:
            run = 0
    counts = list(days)
    if counts and counts[-1][1] == 0:
        counts = counts[:-1]
    current, first = 0, None
    for d, count in reversed(counts):
        if count == 0:
            break
        current, first = current + 1, d
    return {"longest": best, "current": (current, first),
            "active": sum(1 for _, c in days if c > 0)}


def monthly_totals(days: list[Day], months: int = 12) -> list[tuple[str, int]]:
    """Totals for the last `months` calendar months, ending with the month of
    the last day. Returns [("2026-01", 42), ...] oldest first."""
    if not days:
        return []
    totals: dict[str, int] = defaultdict(int)
    for d, count in days:
        totals[d[:7]] += count
    last = date.fromisoformat(days[-1][0])
    keys = []
    y, m = last.year, last.month
    for _ in range(months):
        keys.append(f"{y:04d}-{m:02d}")
        y, m = (y, m - 1) if m > 1 else (y - 1, 12)
    return [(k, totals.get(k, 0)) for k in reversed(keys)]


def drop_flutter_scaffold(languages: dict[str, int]) -> dict[str, int]:
    """In a Flutter repo (Dart plus runner languages), keep only real code."""
    if "Dart" not in languages or not FLUTTER_SCAFFOLD & languages.keys():
        return dict(languages)
    return {k: v for k, v in languages.items() if k not in FLUTTER_SCAFFOLD}


def notebook_code(raw: bytes | str) -> tuple[str, int]:
    """(language, bytes of code-cell source) of a .ipynb file.

    Outputs, markdown cells and metadata are ignored. A file that does not
    parse counts as zero bytes of Python.
    """
    try:
        nb = json.loads(raw)
    except (ValueError, UnicodeDecodeError):
        return "Python", 0
    meta = nb.get("metadata") or {}
    lang = ((meta.get("kernelspec") or {}).get("language")
            or (meta.get("language_info") or {}).get("name") or "python")
    lang = _KERNEL_LANGUAGES.get(str(lang).lower(), str(lang).title())
    cells = nb.get("cells")
    if cells is None:  # nbformat 3 keeps cells inside worksheets
        cells = [c for ws in nb.get("worksheets", []) for c in ws.get("cells", [])]
    size = 0
    for cell in cells:
        if cell.get("cell_type") != "code":
            continue
        src = cell.get("source", cell.get("input", ""))
        if isinstance(src, list):
            src = "".join(src)
        size += len(src.encode("utf-8"))
    return lang, size


def language_share(repos: list[dict], notebooks: dict[str, dict], exclude: set[str],
                   top: int = 5, min_share: float = 0.02) -> list[tuple[str, float]]:
    """Share of code bytes per language over the given repos.

    Each repo is {"languages": {name: bytes}, "notebooks": [blob sha, ...]}.
    Notebook bytes are replaced by the code-cell bytes in `notebooks`
    ({sha: {"language": .., "code_bytes": ..}}); `exclude` drops markup and
    data languages. Small languages fold into "Other", which comes last.
    """
    totals: dict[str, int] = defaultdict(int)
    for repo in repos:
        langs = drop_flutter_scaffold(repo.get("languages", {}))
        for name, size in langs.items():
            if name != NOTEBOOK and name not in exclude:
                totals[name] += size
        for sha in repo.get("notebooks", []):
            nb = notebooks.get(sha)
            if nb and nb["language"] not in exclude:
                totals[nb["language"]] += nb["code_bytes"]
    grand = sum(totals.values())
    if not grand:
        return []
    ranked = sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))
    shown = [(k, v / grand) for k, v in ranked[:top] if v / grand >= min_share]
    other = 1.0 - sum(s for _, s in shown)
    if other >= 0.005:  # anything smaller would print as "Other 0%"
        shown.append(("Other", other))
    else:  # renormalise so the bar still fills its width
        total = sum(s for _, s in shown)
        shown = [(k, s / total) for k, s in shown]
    return shown


def percentages(shares: list[tuple[str, float]]) -> list[int]:
    """Whole percentages that add up to exactly 100 (largest remainder)."""
    if not shares:
        return []
    raw = [s * 100 for _, s in shares]
    floors = [int(r) for r in raw]
    order = sorted(range(len(raw)), key=lambda i: raw[i] - floors[i], reverse=True)
    for i in order[: 100 - sum(floors)]:
        floors[i] += 1
    return floors
