# eLearnKit Parser Specification

Draft 0.1.0-draft.2 · © 2026 eLearnKit contributors · [CC BY 4.0](../LICENSE)

## Scope

The contract covers default package detection, parsing, validation and a selected subset
of metadata. An implementation conforms to this draft when it matches every checked-in
case in both package forms. The examples define the behavior for the supplied inputs.
Other combinations remain open. A library may expose additional information in its own API.

## Adapter protocol

The runner starts one process and sends UTF-8 JSON Lines on standard input. Each
[request](../schemas/request.json) contains exactly one property, `path`, an absolute
local path to a directory or ZIP. The package starts at its root in both forms.
The adapter must use the parser's default settings, handle requests independently, and
write one UTF-8 JSON object per line to standard output in input order. Write logs to
standard error. Exit zero after consuming the stream. A crash, nonzero exit, invalid
response, extra or missing line, or exceeding the 120-second batch timeout fails the run.

Adapters must obtain results from the parser. They may translate native types, names
and diagnostic codes into the shared representation. They must not consult expected
results or select behavior by fixture name.

## Results

The [response schema](../schemas/response.json) defines the allowed fields. Object key
order is immaterial. Keys must be unique. Compare strings exactly after JSON decoding,
arrays in order, and finite numbers by decimal value. Boolean values are distinct from
numbers. Missing fields, nulls, empty strings and empty collections are distinct.

- Return only `{"error":"DETECTION"}` when no supported package is identified. An
  isolated AICC course file and plain HTML both fall in this category.
- Return only `{"error":"PARSE"}` when a recognized package cannot yield metadata.
  Examples include malformed cmi5 XML and an unresolved sole SCORM launch reference.
- On success, return the detected `moduleType` and `edition`, the selected
  `identifier`, `title`, `description` (null if absent) and `launchUrl`, plus
  `details` as described below. Include `errors` and `warnings` as separate arrays
  of diagnostic codes, sorted lexicographically with duplicates preserved. Use empty
  arrays when clean. Omit diagnostic messages and machine-specific paths.

I/O and adapter failures must fail the process. A package error is a normal response
and must allow the next request to run.

## Family rules for the current cases

### SCORM 1.2

Use the manifest ID and default organization title. Traverse nested items to the
launchable resource, decode XML entities in its href and preserve the query string.
Key mastery scores by item ID on the original percentage scale. Return an empty
prerequisites map when absent. An unreferenced resource adds `ORPHANED_RESOURCE`
without replacing the selected launch.

### SCORM 2004

Use the manifest ID, default organization title and referenced resource href.
Distinguish second, third and fourth editions. Key completion thresholds by item ID.
A third-edition decimal threshold implies completedByMeasure true and weight 1.
Preserve the explicit fourth-edition measure, flag and weight. Return an empty map
when absent. Classify no sequencing as NONE, flow alone as MINIMAL, and the
90-second absolute duration limit as FULL.

### AICC

Use the course ID and title, first AU descriptor description and first AU file name.
Join the course structure members to AU system IDs and preserve unit order. Emit
course structure prerequisites as records with the target unit ID, postfix tokens
and optional IDs. A star marks an optional reference. NOT binds before AND, then OR.
Parentheses override that order. Compare [ungrouped](../cases/aicc-expression.json)
and [grouped](../cases/aicc-grouped.json) expressions.

### cmi5

Use course metadata and the first AU URL. Preserve AU ID order, key moveOn values
and mastery scores by AU ID, and use uppercase moveOn names. Omit missing scores
from the map. Absent context templates yield null at course level and an empty
map at AU level.

### Tin Can (xAPI)

Use the first activity for the ID, type, first name, description and launch. Keep all
activity IDs in document order. A missing first launch fails even if a later activity
has one. For localized names use `und` for a missing language and the last value
for a repeated language tag.

## Additional cases in draft 2

- For the supplied pairs of valid manifests, select SCORM 1.2 over cmi5, cmi5
  over AICC, and AICC over Tin Can. Return metadata only from the selected package.
- An IMS manifest alone does not establish a SCORM version. If malformed XML
  prevents identifying the version, return DETECTION. A recognized SCORM version
  with an unresolved launch reference yields PARSE.
- Keep a zero SCORM 1.2 mastery score. For a prerequisite on the second item,
  map its ID to the prerequisite expression and keep the first item's launch.
- A zero SCORM 2004 duration limit by itself keeps the sequencing level at NONE.
- AICC textual OR, AND and NOT have the same precedence as their symbolic forms.
- For the cmi5 contextTemplate extension, preserve course and unit objects separately.
  The unit map uses the AU ID. This extension is specific to the eLearnKit contract.
- Decode XML entities exactly once in Tin Can names and preserve Unicode text.

## Open areas

This draft leaves parser options, remote storage, launch
multiplicity flags, full validation catalogs and runtime
sequencing for future proposals. The shared tests complement each library's native tests.
