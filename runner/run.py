"""Check the corpus or compare an adapter with the shared expectations."""
import argparse
import json
import os
import re
import subprocess
import sys
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from report import matrix, markdown
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


def reject_constant(value):
    raise ValueError(f"Invalid number {value}")


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return result


def decode(line):
    return json.loads(line, parse_float=Decimal, parse_constant=reject_constant,
                      object_pairs_hook=unique_object)


def validator(name):
    schema = decode((ROOT / "schemas" / f"{name}.json").read_text("utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def validate(schema, data, label):
    error = next(schema.iter_errors(data), None)
    if error:
        # oneOf wraps missing nested properties in a generic envelope failure.
        # Prefer the exact field diagnostic for incomplete fourth-edition records.
        pending = [error]
        while pending:
            cause = pending.pop()
            if cause.validator == "required" and cause.message.startswith(("'authored", "'effective")):
                error = cause
                break
            pending.extend(cause.context)
        raise ValueError(f"{label} {error.json_path}: {error.message}")


def validate_diagnostics(expected, package):
    """Check the redundant wire projections and their package-relative sources."""
    codes = []
    for key, severity in (("errors", "ERROR"), ("warnings", "WARNING")):
        if expected[key] != sorted(expected[key]):
            raise ValueError(f"{package.name}: unsorted {key}")
        codes.extend((code, severity) for code in expected[key])
    records = expected["diagnostics"]
    if codes != [(entry["code"], entry["severity"]) for entry in records]:
        raise ValueError(f"{package.name}: diagnostics disagree with errors or warnings")
    for entry in records:
        location = entry["location"]
        if not (package / location).is_file() or expected.get("manifestFile", location) != location:
            raise ValueError(f"{package.name}: invalid diagnostic location {location!r}")


def corpus(root, response):
    cases = {p.stem: p for p in (root / "cases").glob("*.json")}
    fixtures = {p.name for p in (root / "fixtures").iterdir() if p.is_dir()}
    if not cases or cases.keys() != fixtures:
        raise ValueError(f"Empty or unmatched cases and fixtures: {cases.keys() ^ fixtures}")
    result = {}
    for name, path in sorted(cases.items()):
        entry = decode(path.read_text("utf-8"))
        if (not isinstance(entry, dict) or set(entry) != {"purpose", "expected"}
                or not isinstance(entry["purpose"], str) or not entry["purpose"].strip()):
            raise ValueError(f"{name}: expected purpose and expected result")
        if not any(p.is_file() for p in (root / "fixtures" / name).rglob("*")):
            raise ValueError(f"{name}: empty fixture")
        expected = entry["expected"]
        validate(response, expected, name)
        validate_diagnostics(expected, root / "fixtures" / name)
        result[name] = expected
    return result


def check_order(value, name):
    if isinstance(value, dict):
        if list(value) != sorted(value, key=lambda k: k.encode("utf-16-be")):
            raise ValueError(f"{name}: noncanonical full response key order")
        for item in value.values():
            check_order(item, name)
    elif isinstance(value, list):
        for item in value:
            check_order(item, name)


def full_responses(root, cases):
    records = {}
    for path in (root / "full").glob("*.jsonl"):
        with path.open("rb") as stream:
            for line in stream:
                if not line.startswith(b'["') or not line.endswith(b"]\n") or b"\r" in line:
                    raise ValueError(f"{path.name}: expected one LF-terminated pair per line")
                key, _, raw = line[1:-2].partition(b",")
                name = decode(key.decode("utf-8"))
                if not isinstance(name, str) or name.partition("-")[0] != path.stem:
                    raise ValueError(f"{path.name}: invalid case name")
                if name in records:
                    raise ValueError(f"{name}: duplicate full record")
                records[name] = raw
    if records.keys() != cases.keys():
        raise ValueError(f"Unmatched full responses: {records.keys() ^ cases.keys()}")
    schema = validator("full")
    for name, raw in records.items():
        data = decode(raw.decode("utf-8"))
        validate(schema, data, name)
        check_order(data, name)
        summary = cases[name]
        if data.get("error") != summary.get("error"):
            raise ValueError(f"{name}: inconsistent outcome")
        if "metadata" in data:
            metadata = data["metadata"]
            if metadata["moduleEditionType"] != summary["edition"]:
                raise ValueError(f"{name}: inconsistent edition")
            for key in ("moduleType", "manifestFile", "xapiEnabled"):
                if metadata[key] != summary[key]:
                    raise ValueError(f"{name}: inconsistent {key}")
            if data["valid"] != data["validation"]["valid"]:
                raise ValueError(f"{name}: inconsistent validity")
        validation = data["validation"]
        if validation and validation["valid"] != (not validation["errors"]):
            raise ValueError(f"{name}: validation flag disagrees with errors")
        for key, severity in (("errors", "ERROR"), ("warnings", "WARNING")):
            issues = validation[key] if validation else []
            if validation and issues != [issue for issue in validation["allIssues"]
                                         if issue["severity"] == severity]:
                raise ValueError(f"{name}: inconsistent {key} in allIssues")
            if sorted(issue["code"] for issue in issues) != summary[key]:
                raise ValueError(f"{name}: inconsistent {key}")
    return records


def escape_path(base):
    # Match pairs of backslashes first so literal escape-like filenames survive.
    text = json.dumps(base, ensure_ascii=False)[1:-1]
    return re.sub(r"\\\\|\\u00[0-9a-f]{2}", lambda m: m[0][:2] + m[0][2:].upper(),
                  text).encode("utf-8")


def packages(root, cases, temp, full):
    for name, expected in cases.items():
        folder = root / "fixtures" / name
        archive = temp / f"{name}.zip"
        with ZipFile(archive, "w", ZIP_DEFLATED) as output:
            for path in sorted(folder.rglob("*")):
                if path.is_file():
                    output.write(path, path.relative_to(folder))
        for kind, path in (("directory", folder), ("zip", archive)):
            # The two SCORM 1.2 fatal messages include the local package root.
            # Substitute only in the expectation. Never rewrite the response.
            base = str(folder.resolve()) if kind == "directory" else ""
            escaped = escape_path(base)
            wire = full[name].replace(b"{{PACKAGE_ROOT}}", escaped)
            for protocol, value in ((3, expected), (4, wire)):
                yield (f"{name}/{kind}/v{protocol}",
                       {"path": str(path.resolve()), "protocol": protocol}, value)


def difference(expected, actual, path="$"):
    if isinstance(expected, dict) and isinstance(actual, dict):
        if expected.keys() != actual.keys():
            return f"{path}: differing keys {sorted(expected.keys() ^ actual.keys())}"
        for key in expected:
            mismatch = difference(expected[key], actual[key], f"{path}.{key}")
            if mismatch:
                return mismatch
    elif isinstance(expected, list) and isinstance(actual, list):
        if len(expected) != len(actual):
            return f"{path}: expected {len(expected)} entries, got {len(actual)}"
        for i, (left, right) in enumerate(zip(expected, actual)):
            mismatch = difference(left, right, f"{path}[{i}]")
            if mismatch:
                return mismatch
    elif expected != actual or isinstance(expected, bool) != isinstance(actual, bool):
        return f"{path}: expected {expected!r}, got {actual!r}"
    return None


def compare(batch, stdout, response):
    if not stdout.endswith(b"\n"):
        raise ValueError(f"Expected {len(batch)} responses terminated by LF")
    lines = stdout[:-1].split(b"\n")
    if len(lines) != len(batch):
        raise ValueError(f"Expected {len(batch)} responses, received {len(lines)}")
    failures = []
    for (label, _, expected), line in zip(batch, lines):
        try:
            if isinstance(expected, bytes):
                if line == expected:
                    continue
                offset = next((i for i, (a, b) in enumerate(zip(line, expected)) if a != b),
                              min(len(line), len(expected)))
                detail = difference(decode(expected), decode(line.decode("utf-8")))
                mismatch = f"byte {offset}: {detail or 'different JSON encoding'}"
            else:
                actual = decode(line.decode("utf-8"))
                validate(response, actual, "response")
                mismatch = difference(expected, actual)
            if mismatch:
                failures.append(f"{label} {mismatch}")
        except ValueError as exc:
            failures.append(f"{label}: {exc}")
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="validate cases only")
    parser.add_argument("adapter", nargs=argparse.REMAINDER, help="-- command [args...]")
    args = parser.parse_args()
    command = args.adapter
    if command[:1] == ["--"]:
        command = command[1:]
    if args.check == bool(command):
        parser.error("choose --check or supply an adapter command after --")
    request, response = validator("request"), validator("response")
    cases = corpus(ROOT, response)
    full = full_responses(ROOT, cases)
    version = (ROOT / "VERSION").read_text("utf-8").strip()
    print(f"elearning-parser-spec {version}: {len(cases)} cases validated", flush=True)
    if args.check:
        return 0
    with TemporaryDirectory() as temp:
        batch = list(packages(ROOT, cases, Path(temp), full))
        for label, data, _ in batch:
            validate(request, data, label)
        payload = "".join(json.dumps(data) + "\n" for _, data, _ in batch)
        process = subprocess.run(command, input=payload.encode("utf-8"), stdout=subprocess.PIPE,
                                 timeout=120, check=True)
        failures = compare(batch, process.stdout, response)
    report = matrix(batch, failures, version, os.getenv("PARSER_NAME", "local"),
                    os.getenv("PARSER_REVISION", "working tree"))
    print(markdown(report))
    if destination := os.getenv("PARSER_REPORT"):
        Path(destination).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if summary := os.getenv("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as output:
            output.write(markdown(report))
    for failure in failures:
        print(failure, file=sys.stderr)
    print(f"{len(batch) - len(failures)}/{len(batch)} adapter checks passed")
    return int(bool(failures))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        sys.exit(f"Conformance failed: {exc}")
