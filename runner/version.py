"""Enforce eLearnKit's X.Y.Z[-draft.N] version policy."""
import argparse
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NUMBER = r"(0|[1-9][0-9]*)"
FORMAT = re.compile(rf"{NUMBER}\.{NUMBER}\.{NUMBER}(?:-draft\.([1-9][0-9]*))?")


def key(version):
    match = FORMAT.fullmatch(version)
    if not match:
        raise ValueError(f"Expected X.Y.Z or X.Y.Z-draft.N, got {version!r}")
    major, minor, patch, draft = match.groups()
    return int(major), int(minor), int(patch), draft is None, int(draft or 0)


def check(version, previous=None, changed=False, tag=None):
    current = key(version)
    if tag and tag != f"v{version}":
        raise ValueError(f"Tag {tag} disagrees with VERSION {version}")
    if previous:
        old = key(previous)
        if current < old or (changed and current == old):
            raise ValueError(f"Advance VERSION beyond {previous} for contract changes")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base")
    parser.add_argument("--tag")
    args = parser.parse_args()
    previous = git("show", f"{args.base}:VERSION") if args.base else None
    changed = bool(args.base and git("diff", "--name-only", args.base, "HEAD", "--",
                                     "bindings", "cases", "full", "fixtures", "schemas", "specification", "runner/run.py"))
    check((ROOT / "VERSION").read_text().strip(), previous, changed, args.tag)
