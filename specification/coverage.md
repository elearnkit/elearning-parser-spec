# Feature inventory

Coverage here means that the contract includes an executable example. The counts
describe the corpus in 0.2.0-draft.1. Results for any library belong in a separate
compatibility report. Every linked case has a matching package under
[fixtures](../fixtures) and runs in directory and ZIP form.

| Area | Cases | Covered behaviors and examples | Further work |
| --- | ---: | --- | --- |
| SCORM 1.2 | 19 | [Nested launch and query](../cases/scorm12-nested.json), [zero score](../cases/scorm12-zero.json), [prerequisite](../cases/scorm12-prerequisite.json), [duration](../cases/scorm12-duration.json), [multiple diagnostics](../cases/scorm12-sorted-errors.json) | Multiple organizations, resource dependencies, richer LOM |
| SCORM 2004 | 32 | [Second edition](../cases/scorm2004-second.json), [third edition decimal](../cases/scorm2004-decimal.json), [fourth edition threshold](../cases/scorm2004-attributes.json), [attempt limits](../cases/scorm2004-attempts.json), [mixed delivery](../cases/scorm2004-mixed-delivery.json), [inactive randomization](../cases/scorm2004-random-never.json) | Objective mapping, rollup and sequencing rule trees |
| AICC | 10 | [Filename selection](../cases/aicc-file-name.json), [quoted CSV](../cases/aicc-quoted.json), [precedence](../cases/aicc-expression.json), [grouping](../cases/aicc-grouped.json), [text operators](../cases/aicc-words.json) | Course defaults, AU overrides and optional files |
| cmi5 | 10 | [AU order](../cases/cmi5-pair.json), [scoped context](../cases/cmi5-context.json), [score zero](../cases/cmi5-score-0.json), [score one](../cases/cmi5-score-1.json), [missing URL](../cases/cmi5-no-launch.json) | Blocks, launch methods and entitlement |
| Tin Can | 7 | [Activity selection](../cases/tincan-first.json), [language fallback](../cases/tincan-languages.json), [Unicode](../cases/tincan-unicode.json), [query](../cases/tincan-query.json) | Language preference and localized launch selection |
| Unidentified inputs | 2 | [Unknown package](../cases/unknown.json), [malformed IMS](../cases/scorm-malformed.json) | Additional ambiguous manifests |

## Cross-cutting behavior

- Of 80 packages, 66 return metadata, 11 produce PARSE and 3 produce DETECTION.
  Fourteen metadata results include errors. Four include warnings, two alongside errors.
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
