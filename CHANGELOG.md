# Parser specification history

## 0.6.0-draft.11

- Accept numeric XML booleans in local and collection sequencing controls.
  Ignore surrounding XML whitespace when reading rollup decimals and retain
  the decoded source strings in fourth-edition records. Java previously
  returned PARSE for numeric controls and padded minimumPercent.
- Add seven SCORM 2004 packages across three editions for 477 packages and
  1,908 checks. Keep the draft 10 wire format, all 470 prior answers and
  the draft 9 and 8 projections unchanged.
- Describe how the two sequencing `objectives` elements bind by namespace.
  Require objects and arrays at the fourth-edition model positions in both
  schemas. Parser output is unchanged.

## 0.6.0-draft.10

- Add nine fourth-edition source fields to protocol 4. Keep the request, summary
  shape and earlier-edition record shapes. See the [field map](specification/contract.md#draft-10-source-fields).
  The 73 new packages bring the corpus to 470 packages and 1,880 checks.
- Review of the 29 changed draft 9 records (all names below start with scorm2004-)
  found additions only. All 13 fourth-edition facts-* cases gain nullable rule
  and rollup source fields, including the collection and local override.
  The four threshold-only changes are attributes, precise-weight, rounding and
  unidentified-item. Invalid-measure gains the threshold fields and the original
  invalid rule text. Capital-objective, capital-objectives, capital-primaryobjective
  and primary-objective gain null objective minima. Objective-and-rollup gains both
  objective and rollup fields. Capital-rollupaction, capital-rolluprule,
  capital-rolluprules, rollup-completed, rollup-count and rollup-ordered gain rollup
  fields. Rollup-count alone among these records supplies weight and percentage.
- Clarify previously divergent behavior for mixed threshold content, XML numeric
  flags, exact range checks, percentage formatting, escaped objective targets and
  explicit default delivery groups. See the contract for the compatibility boundary.
  Use [draft9.py](runner/draft9.py) or [draft8.py](runner/draft8.py) for older readers.

## 0.6.0-draft.9

- Extend fourth-edition protocol 4 records with authored and effective map
  permissions and rule combinations, plus original limit strings. The request,
  protocol 3 and all existing scalar projections stay unchanged.
- Eight previous full records gain fields. The invalid-measure case has an
  omitted sequencing combination. The three capital-rollup cases, objective-and-rollup,
  rollup-completed, rollup-count and rollup-ordered have rollup groups.
  Only rollup-count has an explicit combination (all on its second group).
- Add 16 packages covering the paired inputs, collection and local definitions,
  and earlier editions. Require XML boolean 0 and 1 on data maps.
  The corpus now checks 397 packages and 1,588 responses.
- Use [draft8.py](runner/draft8.py) for consumers requiring the previous wire shape.

## 0.6.0-draft.8

- Describe the independent API checks in terms of the shared protocol 4 responses.
- Update the draft labels in the contract and coverage inventory. The fixtures,
  expected bytes, protocol and required behavior are unchanged.

## 0.6.0-draft.7

- Add independent checks for detection, metadata-only output and validation.
- Exercise caller-provided storage, registry dispatch, cache reuse and invalidation,
  provider failures, XML byte limits and optional SCORM package sizes.
- Keep all 381 existing fixtures, protocol 4 expectations and path checks unchanged.

## 0.6.0-draft.6

- Add an unreferenced UTF-16 XML asset to a synthetic SCORM 1.2 course.
- Check SCORM 2004 limits with and without a time component in a calendar period.
  The suite now checks 381 packages and 1,524 responses.

## 0.6.0-draft.5

- Add 15 cmi5 and 15 Tin Can cases covering element spelling and sibling order.
  The suite now checks 378 packages and 1,512 responses. Existing responses are unchanged.

## 0.6.0-draft.4

- Add 43 SCORM 2004 cases and support the generic edition when schema versions conflict.
  The suite now checks 348 packages and 1,392 responses. Existing responses are unchanged.

## 0.6.0-draft.3

- Add 28 SCORM 1.2 cases, parent-specific element tables and a generator for Rust, Python and TypeScript.
  The suite now checks 305 packages and 1,220 responses. Existing responses are unchanged.

## 0.6.0-draft.2

- Add compact XML binding data for Rust using `python3 bindings/generate.py rust`.
  The 277 fixtures, expected results and adapter protocols are unchanged.

## 0.6.0-draft.1

- Add 109 original packages across all five formats, bringing the suite to 277
  packages and 1,108 comparisons. Protocols 3 and 4 remain unchanged.
- Expand XML bindings for SCORM component metadata and submanifests, sequencing,
  LOM package settings, extensions, cmi5 objectives and references.
- Cover AICC completion overrides, web launch parameters and xAPI markers.
  Distinguish repeated item IDs from collisions between resource and manifest IDs.

## 0.5.0-draft.1

- Require the complete protocol 4 JSON record byte for byte in addition to
  protocol 3 summary checks. Run 672 comparisons across 168 packages.
- Cover SCORM 1.2 version metadata declared on an organization and preserve
  validation for its dependency-only resource.
- Cover decimal precision, invalid thresholds and time limits, AICC score normalization, extra columns, malformed optional tables, and CDATA in external metadata.
- Include AICC objective and prerequisite tables and a SCORM 2004 global mapping.

## 0.4.0-draft.1

- Introduce protocol 3. Every response now requires `diagnostics` with one
  record per error and warning. Each record includes the code, severity and
  package-relative manifest filename. All 114 prior results retain their
  existing fields and values. New protocol 3 examples bring the total to 147
  packages and 294 comparisons.
- Add six SCORM 1.2 cases covering mastery boundaries, compound prerequisites,
  per-item `timeLimitActions` and repeated warnings. Add seven SCORM 2004 cases
  covering `primaryObjectives`, `rollupActions`, `hiddenNavigation`, combinations
  with flow and repeated warnings.
- Add eight AICC cases. Resolve launch and description by the first CST ROOT
  member, falling back to the first CST row. Keep AU ordering independent.
  Cover multiple prerequisite records, optional references and a renamed CRS.
- Add six cmi5 cases exercising the remaining moveOn combinations and AU score
  scope. Restrict serialized moveOn strings to the five named criteria. Check
  score ranges of 0–1 for cmi5 and 0–100 for SCORM 1.2.
- Add six Tin Can cases for `localizedLaunches` and the eLearnKit text
  `extensions` convention. The first activity still supplies the package launch.
- Migrate by supporting protocol 3 before changing a library pin. Keep
  returning the earlier shapes to adapters requesting earlier protocols.

## 0.3.0-draft.1

- Add 17 paired SCORM 1.2 and 2004 scenarios. The suite now contains 114 packages
  and 228 comparisons with the same protocol 2 request and response schemas.
- Specify course-level Learning Object Metadata (LOM) precedence, organization
  selection, nested item traversal, resource order and recovery after a broken launch.
- Give the four synthetic xAPI support markers executable content that raises an
  error if a consumer tries to run course code. Their expected results are unchanged.

## 0.2.0-draft.1

- Introduce protocol 2 with five additional required metadata fields. Include
  diagnostic arrays on fatal results as well as recoverable results.
- Add 51 packages to the previous 29. Cover partial validation failures, duplicate
  diagnostics, multiple SCOs, sequencing controls, duration precision, version
  handling, support markers, quoted AICC fields, cmi5 score boundaries and URLs.
- To migrate, support protocol 2 in the adapter before changing the library pin.
  The earlier request and response schemas remain available at their original commit.

## 0.1.0-draft.2

- Add ten packages covering format precedence, malformed IMS XML, SCORM prerequisites,
  zero values, textual AICC operators, cmi5 context extensions and multilingual names.
- Keep the draft.1 adapter protocol and all 19 previous examples unchanged.
- Report results by family and package form. Validate version increments on pull requests.

## 0.1.0-draft.1

- Define the JSON Lines adapter protocol, schemas and initial 19 packages.
