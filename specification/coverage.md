# Feature inventory

Coverage here means that the contract includes an executable example. The counts
describe the corpus in 0.3.0-draft.1. Results for any library belong in a separate
compatibility report. Every linked case has a matching package under
[fixtures](../fixtures) and runs in directory and ZIP form.

| Area | Cases | Covered behaviors and examples | Further work |
| --- | ---: | --- | --- |
| SCORM 1.2 | 36 | [Nested launch and query](../cases/scorm12-nested.json), [zero score](../cases/scorm12-zero.json), [prerequisite](../cases/scorm12-prerequisite.json), [duration](../cases/scorm12-duration.json), [multiple diagnostics](../cases/scorm12-sorted-errors.json) | Multiple language preferences, inherited base URLs |
| SCORM 2004 | 49 | [Second edition](../cases/scorm2004-second.json), [third edition decimal](../cases/scorm2004-decimal.json), [fourth edition threshold](../cases/scorm2004-attributes.json), [attempt limits](../cases/scorm2004-attempts.json), [mixed delivery](../cases/scorm2004-mixed-delivery.json), [inactive randomization](../cases/scorm2004-random-never.json) | Objective mapping, rollup and sequencing rule trees |
| AICC | 10 | [Filename selection](../cases/aicc-file-name.json), [quoted CSV](../cases/aicc-quoted.json), [precedence](../cases/aicc-expression.json), [grouping](../cases/aicc-grouped.json), [text operators](../cases/aicc-words.json) | Course defaults, AU overrides and optional files |
| cmi5 | 10 | [AU order](../cases/cmi5-pair.json), [scoped context](../cases/cmi5-context.json), [score zero](../cases/cmi5-score-0.json), [score one](../cases/cmi5-score-1.json), [missing URL](../cases/cmi5-no-launch.json) | Blocks, launch methods and entitlement |
| Tin Can | 7 | [Activity selection](../cases/tincan-first.json), [language fallback](../cases/tincan-languages.json), [Unicode](../cases/tincan-unicode.json), [query](../cases/tincan-query.json) | Language preference and localized launch selection |
| Unidentified inputs | 2 | [Unknown package](../cases/unknown.json), [malformed IMS](../cases/scorm-malformed.json) | Additional ambiguous manifests |

## Paired SCORM scenarios

Each row has a matching example in both editions. Open a case for the expected
result or the corresponding fixture directory for its package contents.

| Behavior | SCORM 1.2 | SCORM 2004 |
| --- | --- | --- |
| Organization title with LOM description and duration | [Case](../cases/scorm12-inline-lom.json) | [Case](../cases/scorm2004-inline-lom.json) |
| Inline title fallback | [Case](../cases/scorm12-fallback-lom.json) | [Case](../cases/scorm2004-fallback-lom.json) |
| Nested external file | [Case](../cases/scorm12-external-lom.json) | [Case](../cases/scorm2004-external-lom.json) |
| External title fallback | [Case](../cases/scorm12-external-title.json) | [Case](../cases/scorm2004-external-title.json) |
| External precedence | [Case](../cases/scorm12-external-replaces.json) | [Case](../cases/scorm2004-external-replaces.json) |
| Absent optional metadata | [Case](../cases/scorm12-missing-external.json) | [Case](../cases/scorm2004-missing-external.json) |
| Inline fallback | [Case](../cases/scorm12-missing-keeps-inline.json) | [Case](../cases/scorm2004-missing-keeps-inline.json) |
| Malformed external file | [Case](../cases/scorm12-malformed-external.json) | [Case](../cases/scorm2004-malformed-external.json) |
| First localized strings | [Case](../cases/scorm12-lom-languages.json) | [Case](../cases/scorm2004-lom-languages.json) |
| Separate resource scope | [Case](../cases/scorm12-resource-scope.json) | [Case](../cases/scorm2004-resource-scope.json) |
| Reversed resource order | [Case](../cases/scorm12-resource-order.json) | [Case](../cases/scorm2004-resource-order.json) |
| Direct reference before a descendant | [Case](../cases/scorm12-deep-launch.json) | [Case](../cases/scorm2004-deep-launch.json) |
| Non-first default organization | [Case](../cases/scorm12-default-second.json) | [Case](../cases/scorm2004-default-second.json) |
| Recovery after a broken reference | [Case](../cases/scorm12-later-launch.json) | [Case](../cases/scorm2004-later-launch.json) |
| Recovery after a missing href | [Case](../cases/scorm12-later-href.json) | [Case](../cases/scorm2004-later-href.json) |
| Asset dependency | [Case](../cases/scorm12-linked-asset.json) | [Case](../cases/scorm2004-linked-asset.json) |
| Course URL and item parameters | [Case](../cases/scorm12-item-parameters.json) | [Case](../cases/scorm2004-item-parameters.json) |

## Cross-cutting behavior

- Of 114 packages, 98 return metadata, 13 produce PARSE and 3 produce DETECTION.
  Eighteen metadata results include errors. Six include warnings, two alongside errors.
- [Repeated codes](../cases/scorm2004-two-bad-refs.json) and
  [separate severity arrays](../cases/scorm2004-mixed-diagnostics.json) exercise
  the [diagnostic catalog](diagnostics.md).
- [Declared resources](../cases/scorm12-orphan.json) and
  [referenced SCOs](../cases/scorm2004-orphan.json) demonstrate different
  launch multiplicity rules. [Two cmi5 AUs](../cases/cmi5-pair.json) share an entry point.
- [Absent](../cases/scorm12-version-absent.json) and
  [dotted versions](../cases/scorm2004-version.json) distinguish course version from edition.
  [Root support markers](../cases/scorm12-statement.json) cover optional xAPI support.
- Mixed packages belong to the selected family. The cases cover
  [SCORM over cmi5](../cases/scorm12-over-cmi5.json),
  [cmi5 over AICC](../cases/cmi5-over-aicc.json) and
  [AICC over Tin Can](../cases/aicc-over-tincan.json).
