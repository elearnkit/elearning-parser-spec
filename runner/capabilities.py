"""Compare public operations with the original Java JSON fragments."""
import json
import subprocess
import sys

from run import ROOT, corpus, full_responses, validator


def expected(wire):
    text = wire.replace(b"{{PACKAGE_ROOT}}", b"").decode()
    if "error" in json.loads(text):
        return None, text, text
    start = len('{"metadata":')
    metadata, end = json.JSONDecoder().raw_decode(text, start)
    validation_start = text.index(',"validation":', end) + len(',"validation":')
    return metadata["moduleType"], text[start:end], text[validation_start:-1]


def main(command):
    if not command:
        sys.exit("usage: python3 runner/capabilities.py <adapter> [args...]")
    cases = corpus(ROOT, validator("response"))
    goldens = full_responses(ROOT, cases)
    inputs = []
    for name in goldens:
        folder = ROOT / "fixtures" / name
        files = {p.relative_to(folder).as_posix(): p.read_bytes().decode("utf-8-sig", "replace")
                 for p in sorted(folder.rglob("*")) if p.is_file()}
        inputs.append(json.dumps(files) + "\n")
    result = subprocess.run(command, input="".join(inputs).encode(), stdout=subprocess.PIPE,
                            timeout=120, check=True)
    lines = result.stdout.split(b"\n")
    if len(lines) != len(inputs) + 1 or lines[-1]:
        raise ValueError("Expected one LF-terminated response per package")
    count = 0
    for (name, wire), line in zip(goldens.items(), lines):
        actual = json.loads(line)
        if not isinstance(actual, list) or len(actual) != 3:
            raise ValueError(f"{name}: expected detection, metadata and validation")
        for label, want, got in zip(("detection", "metadata", "validation"), expected(wire), actual):
            if want is None:
                continue  # A fatal record does not identify a module type.
            if want != got:
                raise ValueError(f"{name}: {label} differs from the Java response")
            count += 1
    print(f"{count} independent API checks passed")


if __name__ == "__main__":
    main(sys.argv[1:])
