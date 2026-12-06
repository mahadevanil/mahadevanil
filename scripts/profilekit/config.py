"""Loads the YAML config files and, for local runs, a .env file."""

import os
from dataclasses import dataclass
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[2]


@dataclass
class Config:
    profile: dict
    projects: list[dict]
    stack: list[dict]


def load(root: Path = ROOT) -> Config:
    def read(name):
        with open(root / name, encoding="utf-8") as f:
            return yaml.safe_load(f) or []

    from .sections.project_art import ARTS  # here, not at the top: sections imports config

    projects = read("projects.yml")
    for p in projects:
        if not p.get("repo") or not p.get("blurb"):
            raise ValueError(f"projects.yml: each project needs repo and blurb: {p}")
        if p.get("art") and p["art"] not in ARTS:
            raise ValueError(f"projects.yml: art must be one of {sorted(ARTS)}: {p}")
        p.setdefault("name", p["repo"].rpartition("/")[2])
    return Config(read("profile.yml"), projects, read("stack.yml"))


def load_env(path: Path) -> None:
    """Set KEY=value lines from a .env file, never overriding real variables."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        value = value.strip().strip('"').strip("'")
        if value and not os.environ.get(key.strip()):
            os.environ[key.strip()] = value
