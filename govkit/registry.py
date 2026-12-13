"""Load agent manifests (registry/*.yaml) and Claude skills (skills/*/SKILL.md) into one register."""
from __future__ import annotations

import pathlib

import yaml


def load_agents(folder) -> list[dict]:
    out = []
    for p in sorted(pathlib.Path(folder).glob("*.y*ml")):
        text = p.read_text()
        try:
            m = yaml.safe_load(text) or {}
        except yaml.YAMLError as e:
            m = {"_parse_error": str(e).splitlines()[0]}
        m.setdefault("id", p.stem)
        m["_file"], m["_text"], m["_kind"] = str(p), text, "agent"
        out.append(m)
    return out


def load_skills(folder) -> list[dict]:
    """A skill is registered from its SKILL.md front matter; governance fields live there too."""
    out = []
    for p in sorted(pathlib.Path(folder).glob("*/SKILL.md")):
        text = p.read_text()
        fm = {}
        if text.startswith("---"):
            fm = yaml.safe_load(text.split("---")[1]) or {}
        gov = fm.get("metadata", {}).get("governance", {}) if isinstance(fm.get("metadata"), dict) else {}
        m = {"id": fm.get("name", p.parent.name), "purpose": fm.get("description"), **gov}
        m.setdefault("model", "any approved")  # skills run inside an approved agent; the model is the agent's
        m["_file"], m["_text"], m["_kind"] = str(p), text, "skill"
        out.append(m)
    return out
