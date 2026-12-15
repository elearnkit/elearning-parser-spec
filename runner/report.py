"""Summarize both package forms, including negative cases, by fixture family."""

FAMILIES = {
    "scorm12": "SCORM 1.2", "scorm2004": "SCORM 2004", "aicc": "AICC",
    "cmi5": "cmi5", "tincan": "Tin Can", "scorm": "Detection", "unknown": "Detection",
}


def matrix(batch, failures, version, implementation, revision):
    failed = {failure.split()[0].rstrip(":") for failure in failures}
    counts = {family: [0, 0] for family in FAMILIES.values()}
    coverage = {family: [] for family in counts}
    for label, _, _ in batch:
        prefix = label.split("/")[0].split("-")[0]
        coverage[FAMILIES[prefix]].append(label)
        bucket = counts[FAMILIES[prefix]]
        bucket[0] += int(label not in failed)
        bucket[1] += 1
    return {
        "version": version, "implementation": implementation, "revision": revision,
        "checks": {key: {"passed": passed, "total": total}
                   for key, (passed, total) in counts.items()},
        "coverage": coverage, "failed": sorted(failed),
    }


def markdown(data):
    checks = data["checks"]
    fields = ["Implementation", "Spec", *checks]
    cells = [f"{data['implementation']} @ `{data['revision'][:12]}`", data["version"]]
    cells.extend(f"{c['passed']}/{c['total']}" if c["total"] else "—" for c in checks.values())
    rows = [fields, ["---"] * len(fields), cells]
    return "\n".join("| " + " | ".join(row) + " |" for row in rows) + "\n"
