# Feature inventory

Coverage here means that the contract includes an executable example. The counts
describe the corpus in 0.6.0-draft.11. Results for any library belong in a separate
compatibility report. Every linked case has a matching package under
[fixtures](../fixtures) and runs in directory and ZIP form.

| Area | Cases | Covered behaviors and examples | Further work |
| --- | ---: | --- | --- |
| SCORM 1.2 | 110 | [Nested launch and query](../cases/scorm12-nested.json), [zero score](../cases/scorm12-zero.json), [prerequisite](../cases/scorm12-prerequisite.json), [duration](../cases/scorm12-duration.json), [multiple diagnostics](../cases/scorm12-sorted-errors.json) | Multiple language preferences, inherited base URLs |
| SCORM 2004 | 257 | [Second edition](../cases/scorm2004-second.json), [third edition decimal](../cases/scorm2004-decimal.json), [fourth edition threshold](../cases/scorm2004-attributes.json), [attempt limits](../cases/scorm2004-attempts.json), [mixed delivery](../cases/scorm2004-mixed-delivery.json), [inactive randomization](../cases/scorm2004-random-never.json), [rollup conditions](../cases/scorm2004-rollup-count.json), [tiny negative scores](../cases/scorm2004-lom-score-tiny.json) | Combined rollup and delivery overrides |
| AICC | 36 | [Filename selection](../cases/aicc-file-name.json), [quoted CSV](../cases/aicc-quoted.json), [precedence](../cases/aicc-expression.json), [grouping](../cases/aicc-grouped.json), [text operators](../cases/aicc-words.json) | Course defaults and AU overrides |
| cmi5 | 39 | [AU order](../cases/cmi5-pair.json), [scoped context](../cases/cmi5-context.json), [score zero](../cases/cmi5-score-0.json), [score one](../cases/cmi5-score-1.json), [missing URL](../cases/cmi5-no-launch.json), [blocks](../cases/cmi5-nested-blocks.json), [launch methods](../cases/cmi5-window.json), [entitlement](../cases/cmi5-pair-entitlement.json) | Conflicting block and AU settings |
| Tin Can | 33 | [Activity selection](../cases/tincan-first.json), [language fallback](../cases/tincan-languages.json), [Unicode](../cases/tincan-unicode.json), [query](../cases/tincan-query.json), [Unicode extensions](../cases/tincan-extension-unicode.json), [multiline extensions](../cases/tincan-extension-multiline.json) | Caller language preference |
| Unidentified inputs | 2 | [Unknown package](../cases/unknown.json), [malformed IMS](../cases/scorm-malformed.json) | Additional ambiguous manifests |

## Protocol 4

All packages require complete serialized results in both forms, including
[organization-level version metadata](../full/scorm12.jsonl)
and [mixed validation issues](../full/scorm2004.jsonl). The full records
distinguish [direct](../cases/scorm2004-global-map.json) and
[nested](../cases/scorm2004-nested-global-map.json) objective mappings,
preserve [weight precision](../cases/scorm2004-precise-weight.json), and
retain [extra AICC columns](../cases/aicc-additional-columns.json).
[Malformed optional tables](../cases/aicc-malformed-prerequisites.json)
and [invalid times](../cases/scorm12-invalid-time.json) cover fatal outcomes.

The [word](../cases/scorm2004-lexical-words.json) and
[digit](../cases/scorm2004-lexical-digits.json) cases set opposite values
for 15 flags on the local and referenced groups. The
[decimal baseline](../cases/scorm2004-lexical-decimal.json) pairs with
[padded percentage](../cases/scorm2004-lexical-percent-space.json) and
[padded weight](../cases/scorm2004-lexical-weight-space.json).
[Second](../cases/scorm2004-lexical-2nd.json) and
[third](../cases/scorm2004-lexical-3rd.json) editions combine both forms.

The [fourth-edition baseline](../cases/scorm2004-facts-base.json) pairs with
[denial](../cases/scorm2004-facts-write-false.json),
[sequencing any](../cases/scorm2004-facts-seq-any.json),
[rollup all](../cases/scorm2004-facts-roll-all.json) and
[zero time](../cases/scorm2004-facts-zero.json). The
[collection](../cases/scorm2004-facts-collection.json) combines local overrides,
an inherited definition, extension limits and independent map permissions.

Draft 10 adds 73 packages with the prefix `scorm2004-intake-`. The 19 threshold
cases include [mixed content](../cases/scorm2004-intake-threshold-mixed.json)
and a [third-edition scalar](../cases/scorm2004-intake-threshold-third.json).
The 13 rule, objective and rollup decimal cases include
[a negative tie](../cases/scorm2004-intake-rules-signed.json) and
[a binary collision](../cases/scorm2004-intake-rollup-precise.json).
The 25 group cases vary each local group against the
[same shared definition](../cases/scorm2004-intake-groups-absent.json).
The 16 map cases include [ordered targets](../cases/scorm2004-intake-maps-ordered.json),
[numeric flags](../cases/scorm2004-intake-maps-digits.json) and
[an unresolved identity](../cases/scorm2004-intake-maps-unresolved.json).

## New in protocol 3

- SCORM 1.2 examples cover [paired score boundaries](../cases/scorm12-mastery-boundaries.json),
  [compound prerequisite text](../cases/scorm12-prerequisite-expression.json) and
  [different timeout actions per item](../cases/scorm12-item-timeouts.json).
- SCORM 2004 separates [navigation alone](../cases/scorm2004-hidden-navigation.json)
  from [navigation with flow](../cases/scorm2004-flow-and-navigation.json). Compare
  [ordered rollup actions](../cases/scorm2004-rollup-ordered.json) with a
  [parent objective and rollup](../cases/scorm2004-objective-and-rollup.json).
- AICC isolates [descriptor lookup](../cases/aicc-descriptor-order.json),
  [ROOT selection](../cases/aicc-late-root.json), [fallback](../cases/aicc-no-root.json),
  [AU file order](../cases/aicc-unit-order.json) and a
  [multi-row prerequisite chain](../cases/aicc-dependency-chain.json).
- cmi5 distinguishes [AND](../cases/cmi5-and-passed.json) from
  [OR](../cases/cmi5-or-passed.json), [an explicit exemption](../cases/cmi5-not-applicable.json)
  and [different scores in the same course](../cases/cmi5-opposite-boundaries.json).
- Tin Can distinguishes the [first launch from a repeated language](../cases/tincan-repeated-launch.json)
  and preserves [extensions](../cases/tincan-extensions.json) within
  [the selected activity](../cases/tincan-later-extension.json).
- Validation covers a [renamed manifest on fatal failure](../cases/aicc-renamed-no-title.json)
  and [two identical warnings after an error](../cases/scorm2004-repeated-warnings.json).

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

- Of 477 packages, 447 return metadata, 27 produce PARSE and 3 produce DETECTION.
  23 metadata results include errors. 103 include warnings, 6 alongside errors.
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
