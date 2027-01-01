"""Emit a native, dependency-free copy of the XML field table on stdout."""
import argparse
import json
from pathlib import Path

SPECIAL = {"decimal", "bool", "int", "float", "duration", "text", "context", "threshold",
           "single", "descriptions", "langStrings", "vocab"}


def render(models, language):
    for model, fields in models.items():
        for key, (_, kind, _) in fields.items():
            if kind.removeprefix("fourth:").removeprefix("*") not in SPECIAL | models.keys():
                raise ValueError(f"Unknown field type {model}.{key}: {kind}")
    if language == "rust":
        # A data file embedded with include_str! avoids generating executable source.
        return json.dumps(models, ensure_ascii=False, separators=(",", ":")) + "\n"
    python = language == "python"
    header = "Generated from the parser specification XML bindings."
    if python:
        lines = ["# " + header, "MODELS = {"]
    else:
        lines = ["// " + header,
                 "export const models: Record<string, Record<string, "
                 "[string, string, string | boolean | number | null]>> = {"]
    for model, fields in models.items():
        lines.append(f'  "{model}": {{')
        for key, (name, kind, default) in fields.items():
            default = repr(default) if python and not isinstance(default, str) else json.dumps(default)
            lines.append(f'    "{key}": ["{name}", "{kind}", {default}],')
        lines.append("  },")
    lines.append("}" if python else "};")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=["python", "typescript", "rust"])
    table = json.loads(Path(__file__).with_name("xml.json").read_text("utf-8"))
    print(render(table, parser.parse_args().language), end="")
