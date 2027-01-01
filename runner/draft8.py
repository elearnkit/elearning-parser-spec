"""Project canonical draft 9 or 10 JSON Lines to the draft 8 protocol 4 shape."""
import json
import re
import sys


class Number(str):
    """Keep canonical number tokens verbatim, including fractional trailing zeros."""


def encode(value):
    if isinstance(value, Number):
        return str(value)
    if isinstance(value, dict):
        return "{" + ",".join(encode(k) + ":" + encode(v) for k, v in value.items()) + "}"
    if isinstance(value, list):
        return "[" + ",".join(map(encode, value)) + "]"
    text = json.dumps(value, ensure_ascii=False)
    return re.sub(r"\\\\|\\u00[0-9a-f]{2}", lambda m: m[0][:2] + m[0][2:].upper(), text)


DRAFT10 = {
    "authoredText", "authoredCompletedByMeasure", "authoredMinProgressMeasure",
    "authoredProgressWeight", "authoredMinNormalizedMeasure", "authoredMeasureThreshold",
    "authoredObjectiveMeasureWeight", "authoredMinimumPercent", "authoredTargetObjectiveID",
}

FACTS = DRAFT10 | {
    "authoredReadSharedData", "authoredWriteSharedData",
    "effectiveReadSharedData", "effectiveWriteSharedData",
    "authoredConditionCombination", "effectiveConditionCombination",
    "authoredAttemptAbsoluteDurationLimit", "authoredAttemptExperiencedDurationLimit",
    "authoredActivityAbsoluteDurationLimit", "authoredActivityExperiencedDurationLimit",
}


def strip_facts(node, fields):
    if isinstance(node, list):
        for child in node:
            strip_facts(child, fields)
    elif isinstance(node, dict):
        for key in list(node):
            if key in fields:
                del node[key]
            else:
                strip_facts(node[key], fields)


def project(line, fields=FACTS):
    record = json.loads(line, parse_float=Number, parse_int=Number)
    metadata = record.get("metadata", {})
    if metadata.get("moduleEditionType") != "SCORM_2004_4TH_EDITION":
        return line
    strip_facts(metadata["manifest"], fields)
    return encode(record).encode("utf-8") + b"\n"


if __name__ == "__main__":
    for line in sys.stdin.buffer:
        sys.stdout.buffer.write(project(line))
