"""Check the corpus or compare an adapter with the shared expectations."""
import argparse
import json
import os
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


def packages(root, cases, temp):
    for name, expected in cases.items():
        folder = root / "fixtures" / name
        archive = temp / f"{name}.zip"
        with ZipFile(archive, "w", ZIP_DEFLATED) as output:
            for path in sorted(folder.rglob("*")):
                if path.is_file():
                    output.write(path, path.relative_to(folder))
        for kind, path in (("directory", folder), ("zip", archive)):
            yield f"{name}/{kind}", {"path": str(path.resolve()), "protocol": 3}, expected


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
    lines = stdout.removesuffix("\n").split("\n") if stdout else []
    if len(lines) != len(batch):
        raise ValueError(f"Expected {len(batch)} responses, received {len(lines)}")
    failures = []
    for (label, _, expected), line in zip(batch, lines):
        try:
            actual = decode(line)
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
    version = (ROOT / "VERSION").read_text("utf-8").strip()
    print(f"elearning-parser-spec {version}: {len(cases)} cases validated", flush=True)
    if args.check:
        return 0
    with TemporaryDirectory() as temp:
        batch = list(packages(ROOT, cases, Path(temp)))
        for label, data, _ in batch:
            validate(request, data, label)
        payload = "".join(json.dumps(data) + "\n" for _, data, _ in batch)
        process = subprocess.run(command, input=payload, stdout=subprocess.PIPE,
                                 encoding="utf-8", timeout=120, check=True)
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
