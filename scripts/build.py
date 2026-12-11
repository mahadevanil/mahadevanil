"""Rebuild the profile README: fetch GitHub data, draw every SVG, fill README.md.

    python scripts/build.py            fetch fresh data (needs GITHUB_TOKEN)
    python scripts/build.py --offline  redraw from the cached assets/data.json

Tokens come from the environment, or from a local .env file. PROFILE_TOKEN
(a personal token) is preferred when set: it can count private repos.
If fetching fails, the last good data in assets/data.json is used instead.
Nothing is written unless every image renders as valid SVG.
"""

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from profilekit import config, github, readme  # noqa: E402
from profilekit.layout import SIZES  # noqa: E402
from profilekit.sections import Context, activity, header, links, projects, stack, stats, titles  # noqa: E402
from profilekit.theme import THEMES  # noqa: E402

ROOT = config.ROOT
ASSETS = ROOT / "assets"
CACHE = ASSETS / "data.json"

# Template placeholder -> section module, in page order.
SECTIONS = {"header": header, "links": links, "projects": projects,
            "activity": activity, "stack": stack, "stats": stats}


def get_data(cfg: config.Config, offline: bool) -> dict:
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else None
    profile_token = os.environ.get("PROFILE_TOKEN", "").strip()
    actions_token = os.environ.get("GITHUB_TOKEN", "").strip()
    # Personal token first (sees private repos); the Actions token as backup,
    # so an expired PROFILE_TOKEN still gives a fresh public-only build.
    tokens = [(t, personal) for t, personal in ((profile_token, True), (actions_token, False))
              if t and not (not personal and t == profile_token)]
    if offline or not tokens:
        if cache is None:
            sys.exit("No token and no assets/data.json: set GITHUB_TOKEN or PROFILE_TOKEN.")
        print("Using cached data (offline)." if offline else "No token set: using cached data.")
        return cache
    for token, personal in tokens:
        print(f"Fetching data for {cfg.profile['login']}"
              f" ({'PROFILE_TOKEN' if personal else 'GITHUB_TOKEN'})")
        try:
            return github.fetch(
                github.Client(token), cfg.profile["login"], cfg.projects,
                include_private=personal and bool(cfg.profile.get("include_private_languages")),
                sees_private=personal,
                notebook_cache=(cache or {}).get("notebooks", {}),
            )
        except (github.GitHubError, OSError, KeyError, ValueError) as e:
            print(f"::warning::Fetch failed ({e})", file=sys.stderr)
    if cache is None:
        sys.exit("Every fetch failed and there is no assets/data.json to fall back on.")
    print("::warning::Using last good data from assets/data.json.", file=sys.stderr)
    return cache


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--offline", action="store_true", help="use assets/data.json only")
    args = parser.parse_args()

    config.load_env(ROOT / ".env")
    cfg = config.load()
    data = get_data(cfg, args.offline)
    ctx = Context(cfg, data)

    sections = {key: mod.images(ctx) for key, mod in SECTIONS.items()}
    sections.update(titles.images(ctx))
    files: dict[str, str] = {}
    for images in sections.values():
        for img in images:
            for size in SIZES:
                for name, theme in THEMES.items():
                    files[f"{img.name}-{size}-{name}.svg"] = img.draw(size, theme)
    template = (ROOT / "README.template.md").read_text(encoding="utf-8")
    text = readme.fill(template, sections)

    # Everything rendered: now write, touching only files that changed.
    changed = 0
    for stale in set(p.name for p in ASSETS.glob("*.svg")) - files.keys():
        (ASSETS / stale).unlink()
        changed += 1
    outputs = {ASSETS / n: s for n, s in files.items()}
    outputs[ROOT / "README.md"] = text
    outputs[CACHE] = json.dumps(data, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    for path, content in outputs.items():
        if not path.exists() or path.read_text(encoding="utf-8") != content:
            path.write_text(content, encoding="utf-8", newline="\n")
            changed += 1
    print(f"Done: {len(files)} images, {changed} file(s) changed.")


if __name__ == "__main__":
    main()
