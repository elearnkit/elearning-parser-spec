# Parser specification history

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
