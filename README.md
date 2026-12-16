# eLearnKit parser specification

This draft defines observable behavior that eLearnKit parsers can share across languages.
Each case pairs a small, original package with an expected JSON response. The runner tests
both the summary and the full serialized result for each directory and its generated ZIP.

Read the [contract](specification/contract.md), then compare the
[SCORM 1.2 package](fixtures/scorm12-nested/imsmanifest.xml) with its
[expected result](cases/scorm12-nested.json). The current draft is recorded in [VERSION](VERSION).

| Family | Examples |
| --- | --- |
| SCORM 1.2 | External LOM, nested launches, default organization, mastery scores, time limits |
| SCORM 2004 | Editions 2–4, metadata scope, resource order, completion thresholds, flow, objectives, rollup actions |
| AICC | ROOT selection, reordered file joins, prerequisite precedence, optional references, incomplete package |
| cmi5 | AU order, moveOn, scores, malformed XML |
| Tin Can (xAPI) | Activity selection, localized launches, text extensions |

An additional package tests unknown format detection. Passing these examples demonstrates
agreement on the tested behavior. Formal standards certification and runtime behavior are
outside the scope of this project.

The [feature inventory](specification/coverage.md) maps behavior to concrete examples.
The [diagnostic catalog](specification/diagnostics.md) shows which outcomes preserve
metadata. Draft 0.6 tests 381 packages in both forms for 1,524 comparisons. Protocol 4
requires byte-identical [full responses](full) including nested manifests and validation.
Protocol 3 retains the summary checks. Each result includes structured diagnostics with code, severity
and source filename. Adapters supporting earlier drafts should retain protocol 2
and path-only response shapes for those requests.

The [file access profile](specification/storage.md) and [API profile](specification/capabilities.md)
test caller-provided storage and independent parser operations separately.

## Compatibility

See the [version policy](VERSIONING.md) and [change history](CHANGELOG.md).
The runner prints a per-family table. Set `PARSER_REPORT` to a
file path for JSON output and `PARSER_NAME` and `PARSER_REVISION` for provenance.

## Run the checks

Use Python 3.11 or later. From the repository root, run the following commands.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python runner/run.py --check
python -m unittest discover -s runner
```

The commands above check the corpus and runner. To test a parser, supply its adapter command.

```sh
python runner/run.py -- /path/to/adapter
```

The adapter reads one [request](schemas/request.json) per line and writes one
[summary](schemas/response.json) or [full result](schemas/full.json) per line. It can use any language. A mismatch reports
the case, package form and first differing field, and exits nonzero.

## Maintain parity

Pin each library's CI to a reviewed commit of this repository. To propose behavior,
add a directory under `fixtures/`, a same-named JSON file under `cases/` and a contract
change in one pull request. Explain the expected result independently of any implementation.
Use original, minimal examples and add a nearby counterexample when possible.
Review changed expectations explicitly. Keep [full records](full) under review with the summaries. Never update expectations automatically during tests.

During the draft, identify test runs by commit and [draft version](VERSION). Advance
the draft version when changing the contract or cases. Update each library's pin through
a pull request and record any disagreement before claiming support for the new version.

## Licensing

[CC BY 4.0](LICENSES/CC-BY-4.0.txt) covers the written specification and documentation prose.
[Apache 2.0](LICENSES/Apache-2.0.txt) covers code, examples, fixtures, expected results
and schemas. See [LICENSE](LICENSE) for attribution and scope.
