#!/usr/bin/env python3
"""Structural check for the thirteen decor briefs — no Blender needed.

Verifies that the briefs, the per-brief scripts and the geometry agree:

* every decor piece has a unique id and a valid slot;
* every agent with decor has a ``scripts/<agent>.py`` that names all of its
  piece ids;
* every agent with decor has a ``briefs/<agent>.md``;
* no script or brief exists for an agent that has no pieces.

By default, still-queued briefs are reported as warnings so an incremental PR
passes. Pass ``--require-all`` to make full coverage an error (use this once all
thirteen briefs are in).

    python briefs_check.py
    python briefs_check.py --require-all
"""

import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import piece_specs  # noqa: E402

SCRIPTS = os.path.join(HERE, "scripts")
BRIEFS = os.path.join(HERE, "briefs")

SQUAD = [
    "eli", "taylor", "grady", "bridget", "kori", "katrina", "trinity",
    "alex", "zane", "quinn", "max", "derek", "ryan",
]


def collect():
    """Return {agent: [piece ids]} for every per-agent decor piece."""
    by_agent = {}
    for piece in piece_specs.PIECES:
        agent = piece.get("agent")
        if agent:
            by_agent.setdefault(agent, []).append(piece["id"])
    return by_agent


def check(require_all=False):
    errors = []
    warnings = []

    ids = [piece["id"] for piece in piece_specs.PIECES]
    duplicates = sorted({pid for pid in ids if ids.count(pid) > 1})
    for pid in duplicates:
        errors.append(f"duplicate piece id: {pid}")

    for piece in piece_specs.PIECES:
        if piece["slot"] not in piece_specs.SLOTS:
            errors.append(f"{piece['id']}: unknown slot {piece['slot']!r}")

    by_agent = collect()
    unknown_agents = sorted(set(by_agent) - set(SQUAD))
    for agent in unknown_agents:
        errors.append(f"decor pieces for unknown agent {agent!r}")

    script_agents = set()
    if os.path.isdir(SCRIPTS):
        for name in sorted(os.listdir(SCRIPTS)):
            if not name.endswith(".py") or name.startswith("__"):
                continue
            agent = name[:-3]
            script_agents.add(agent)
            if agent not in by_agent:
                errors.append(f"scripts/{name}: no decor pieces for {agent!r}")
                continue
            with open(os.path.join(SCRIPTS, name), encoding="utf-8") as fh:
                text = fh.read()
            for pid in by_agent[agent]:
                if pid not in text:
                    errors.append(f"scripts/{name}: does not name {pid}")
    else:
        errors.append("scripts/ folder is missing")

    brief_agents = set()
    if os.path.isdir(BRIEFS):
        for name in sorted(os.listdir(BRIEFS)):
            if name.endswith(".md") and name != "README.md":
                brief_agents.add(name[:-3])
    else:
        errors.append("briefs/ folder is missing")

    for agent in SQUAD:
        if agent not in by_agent:
            errors.append(f"no decor pieces for squad agent {agent!r}")
            continue
        missing = []
        if agent not in script_agents:
            missing.append(f"scripts/{agent}.py")
        if agent not in brief_agents:
            missing.append(f"briefs/{agent}.md")
        for item in missing:
            if require_all:
                errors.append(f"missing {item}")
            else:
                warnings.append(f"missing {item} (queued brief)")

    return errors, warnings, by_agent, script_agents, brief_agents


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-all", action="store_true",
                        help="treat queued briefs as errors")
    args = parser.parse_args(argv)

    errors, warnings, by_agent, script_agents, brief_agents = check(
        require_all=args.require_all)

    total = sum(len(pieces) for pieces in by_agent.values())
    covered = sorted(script_agents & set(by_agent))
    print(f"decor pieces: {total} across {len(by_agent)} agents")
    print(f"briefs: {len(brief_agents)}/13   scripts: {len(covered)}/13")
    for agent in SQUAD:
        pieces = by_agent.get(agent, [])
        mark = "ok" if agent in script_agents and agent in brief_agents else "--"
        print(f"  {mark:2} {agent:8} {len(pieces)} piece(s)")

    for message in warnings:
        print(f"warning: {message}")
    for message in errors:
        print(f"error: {message}")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
