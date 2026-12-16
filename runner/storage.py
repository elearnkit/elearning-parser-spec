"""Check a recording custom FileAccess adapter against protocol 4 golden bytes."""
import json
import subprocess
import sys

from run import ROOT, corpus, escape_path, full_responses, validator

BASE = "bucket/courses/café"
TRAPS = {"unrelated.xml", "assets/movie.mp4", "unused.crs", "notes/extra.xml"}


def requests():
    cases = corpus(ROOT, validator("response"))
    for name, expected in full_responses(ROOT, cases).items():
        folder = ROOT / "fixtures" / name
        files = {p.relative_to(folder).as_posix(): list(p.read_bytes())
                 for p in sorted(folder.rglob("*")) if p.is_file()}
        if TRAPS.intersection(files):
            raise ValueError("Provider trap collides with fixture")
        files.update({p: [] for p in sorted(TRAPS)})
        wire = expected.replace(b"{{PACKAGE_ROOT}}", escape_path(BASE))
        yield name, [BASE, files, None, {}], wire
        yield "cache-" + name, [BASE, files, None, {"cache": True}], wire
        if wire.startswith(b'{"metadata":'):
            yield "registry-" + name, [BASE, files, None, {"registry": True}], wire
        if name == "scorm12-external-lom":
            yield "clear-cache", [BASE, files, None, {"cache": True, "clear": True}], wire
            limit = len(files["imsmanifest.xml"])
            size = sum(map(len, files.values()))
            options = {"maxManifestSize": limit, "calculateModuleSize": True}
            sized = wire.replace(b'"sizeOnDisk":-1', f'"sizeOnDisk":{size}'.encode())
            if sized == wire:
                raise ValueError("Expected an unknown default package size")
            yield "configured-size", [BASE, files, None, options], sized
            small = {"maxManifestSize": limit - 1}
            rejected = b'{"error":"PARSE","validation":null}'
            yield "manifest-limit", [BASE, files, None, small], rejected
            retry = {"cache": True, "maxManifestSize": 0}
            yield "bounded-retry", [BASE, files, None, retry], rejected
    for mode in ({}, {"registry": True}, {"cache": True}):
        yield "storage-error", [BASE, {"imsmanifest.xml": []}, "imsmanifest.xml", mode], None


def check(name, request, expected, result):
    wire, reads = result
    if not isinstance(reads, list) or any(not isinstance(p, str) for p in reads):
        raise ValueError(f"{name}: invalid read trace")
    forbidden = TRAPS | {"xAPI.js", "sendStatement.js"}
    if name.removeprefix("registry-").removeprefix("cache-") == "scorm12-unrelated-xml":
        forbidden.add("notes.xml")
    if set(reads).intersection(forbidden) or set(reads).difference(request[1]):
        raise ValueError(f"{name}: unexpected reads {reads}")
    # Only the controlled warm pair guarantees EOF and retention. Other parsers
    # may finish before EOF, and the trace alone cannot establish completion.
    if name == "cache-scorm12-external-lom" and len(set(reads)) != len(reads):
        raise ValueError(f"{name}: a retained body was reopened")
    if name == "clear-cache" and sorted(reads) != ["imsmanifest.xml"] * 2 + ["notes/course.xml"] * 2:
        raise ValueError(f"{name}: invalidation did not reload metadata")
    if name == "manifest-limit" and reads != ["imsmanifest.xml"]:
        raise ValueError(f"{name}: additional reads after limit exceeded")
    if name == "bounded-retry" and reads not in (["imsmanifest.xml"], ["imsmanifest.xml"] * 2):
        raise ValueError(f"{name}: expected one buffered read or two interrupted reads")
    external = {"configured-size", "scorm12-external-lom", "registry-scorm12-external-lom",
                "cache-scorm12-external-lom"}
    if name in external and set(reads) != {"imsmanifest.xml", "notes/course.xml"}:
        raise ValueError(f"{name}: expected manifest and external LOM, got {reads}")
    if expected is None:
        if wire is not None or reads != [request[2]]:
            raise ValueError(f"{name}: expected a propagated I/O failure")
    elif not isinstance(wire, str) or wire.encode() != expected:
        raise ValueError(f"{name}: protocol 4 mismatch after {reads}")


def main(command):
    if not command:
        sys.exit("usage: python3 runner/storage.py <adapter> [args...]")
    batch = list(requests())
    data = "".join(json.dumps(req) + "\n" for _, req, _ in batch)
    result = subprocess.run(command, input=data.encode(), stdout=subprocess.PIPE,
                            check=True, timeout=120)
    lines = result.stdout.split(b"\n")
    if len(lines) != len(batch) + 1 or lines[-1]:
        raise ValueError("Expected one LF-terminated response per request")
    for row, line in zip(batch, lines):
        check(*row, json.loads(line))
    print(f"{len(batch)}/{len(batch)} storage checks passed")


if __name__ == "__main__":
    main(sys.argv[1:])
