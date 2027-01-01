# eLearnKit Parser Specification

Draft 0.6.0-draft.11 · © 2026 eLearnKit contributors · [CC BY 4.0](../LICENSE)

## Scope

Every case requires two responses for both its directory and its ZIP.
Protocol 3 checks the portable summary, including convenience values such as
the launch URL. Protocol 4 checks the complete serialized parse and validation
result. A failure of either response fails conformance.

A parser must ignore unreferenced XML assets when decoding course metadata.
The [unrelated XML case](../cases/scorm12-unrelated-xml.json) includes a
UTF-16 document outside the manifest and its references. It must return
the same result as the [original course](../cases/scorm12-linked-asset.json).

## Adapter protocol

The runner starts one process and sends UTF-8 JSON Lines on standard input. Each
[request](../schemas/request.json) has two required fields. Set `protocol` to the integer
`3` or `4` and `path` to an absolute local path to a directory or ZIP. For example,
`{"protocol":3,"path":"/courses/example.zip"}`. The package starts at its root
in both forms. An adapter supporting multiple versions must select the response
shape per request. Protocol 2 uses the 0.2 and 0.3 schemas. Path-only requests
use the 0.1 contract. Suppress protocol 3 fields for earlier versions.
The adapter must use the parser's default settings, handle requests independently, and
write one UTF-8 JSON object per line to standard output in input order. Write logs to
standard error. Exit zero after consuming the stream. A crash, nonzero exit, invalid
response, extra or missing line, or exceeding the 120-second batch timeout fails the run.

Adapters must obtain results from the parser. They may translate native types, names
and diagnostic codes into the shared representation. They must not consult expected
results or select behavior by fixture name.

## Protocol 4 full response

The [full corpus](../full) groups cases by filename prefix. Each LF-terminated
line is a pair `["case-name",response]`. The runner extracts the bytes between
the first comma and final bracket, without parsing and reserializing them.
The adapter emits only the response followed by LF.

Each [full record](../full) is normative. The [envelope schema](../schemas/full.json)
checks structure. The runner additionally compares **all bytes** of the complete
record, including every nested property, array element, duplicate diagnostic,
default, empty value, null, number spelling and string escape. Emit compact UTF-8
without a BOM and end each record with one LF. Sort object names recursively by
UTF-16 code unit order. Preserve all array order, including validation traversal
order. Emit literal non-ASCII characters, escape quotes and backslashes, use
short escapes for control characters where available and uppercase hexadecimal
otherwise. Do not trim text or substitute equivalent number representations.

Success includes `metadata` with the entire manifest and format-specific
derived properties, `valid`, and `validation`. Both validity flags must agree.
Validation contains `allIssues` in original order and its stable severity
partitions `errors` and `warnings`. Include the code, severity, location, message
and suggested fix on every issue. Fatal responses contain `error` and
`validation`, which is null when no validation result exists.

In the two SCORM 1.2 fatal message fixtures, the literal placeholder
`{{PACKAGE_ROOT}}` in the expectation denotes the JSON-escaped absolute directory
path or the empty string for ZIP input. The runner expands the expectation before
comparison and never modifies adapter output. The organization-level version
[example](../full/scorm12.jsonl) also preserves the warning
for a resource referenced only through a dependency.

## XML element spelling

Keep XML well-formedness checks case-sensitive. After namespace handling,
match the parent-specific local names in [the element table](../bindings/elements.json)
without regard to ASCII case. The empty parent represents the document root.
Preserve foreign cmi5 namespaces and the spelling of extension data. Do not
lowercase text, identifiers, or arbitrary element names.

For repeated children matched to the same property, a change of spelling starts a
new group. Retain the last group, in document order, for both summary and full
metadata. For example, [Organization followed by organization](../cases/scorm12-mixed-organization-before.json)
binds differently from [the reverse order](../cases/scorm12-mixed-organization-after.json).
The same selected children determine resource references and diagnostics.
[Tin Can activities](../cases/tincan-mixed-activity-before.json) accumulate across
spellings. In SCORM 2004, the sequencing children `primaryObjective`, `objective`,
`mapInfo` and `minNormalizedMeasure` require exact case in their respective
objective models. LOM `string` is distinct from `String` for title fallback.

In the SCORM spelling cases, use the first exactly spelled `schemaversion`
declaration for detection. If only a case variant is present, consult the
manifest's `xmlns:adlcp` declaration. The following URIs distinguish the
versions.

| ADL CP namespace URI | Module type |
| --- | --- |
| `http://www.adlnet.org/xsd/adlcp_v1p2` | SCORM_2004 |
| `http://www.adlnet.org/xsd/adlcp_v1p3` | [SCORM_2004](../cases/scorm2004-capital-schemaversion.json) |
| `http://www.adlnet.org/xsd/adlcp_rootv1p2` | [SCORM_12](../cases/scorm12-capital-schemaversion.json) |

In these cases, an absent ADL CP namespace defaults to SCORM_12.

For SCORM 2004 the last case-insensitively bound version determines the edition.
If the first exact declaration selects SCORM 2004 and the
last declares 1.2, retain module type SCORM_2004 and report the generic edition
SCORM_2004, as in [the conflicting declarations case](../cases/scorm2004-mixed-schemaversion-after.json).

## Protocol 3 summary

The [response schema](../schemas/response.json) defines the allowed fields. Object key
order is immaterial. Keys must be unique. Compare strings exactly after JSON decoding,
arrays in order, and finite numbers by decimal value. Boolean values are distinct from
numbers. Missing fields, nulls, empty strings and empty collections are distinct.

Every result includes `errors` and `warnings` arrays, sorted lexicographically by
code with duplicates preserved. Use empty arrays when there are no diagnostics.
Every result also includes `diagnostics`. For each code in `errors`, emit one
object with the same `code`, severity `ERROR` and a `location`. Then repeat
for `warnings` with severity `WARNING`. Preserve array order and multiplicity.
The location is the package-relative manifest filename, including on fatal
validation errors. Omit diagnostic messages and machine-specific paths.
See the [diagnostic catalog](diagnostics.md) for location and recovery examples.

- Return `{"error":"DETECTION","errors":[],"warnings":[],"diagnostics":[]}` when no supported package
  is identified. An isolated AICC course file and plain HTML both fall in this category.
- When a recognized package cannot yield metadata, return `error` equal to `PARSE`
  and all three arrays. See the [missing first activity launch](../cases/tincan-no-launch.json).
- When metadata is available, omit `error`. Return `moduleType`, `edition`,
  `identifier`, `title`, `description` (null if absent), `launchUrl`, the five
  fields below and format-specific `details`. Preserve usable metadata even when
  validation reports errors. A metadata result is valid if its errors array is empty.

### Core metadata

| Field | Normalization in the supplied cases |
| --- | --- |
| `version` | Preserve the SCORM manifest version or AICC Course section Version as a string. Use null when absent. Never substitute a detected format edition. |
| `manifestFile` | Use the selected package-relative filename. Preserve the actual CRS filename for AICC. Exclude temporary extraction paths and ZIP names. |
| `durationSeconds` | Express LOM technical duration as nonnegative decimal seconds. PT1H2M3.5S becomes 3723.5. Use zero for unavailable duration. Sequencing limits are separate. |
| `multipleLaunchableUnits` | Report whether the format exposes multiple launch units under the conventions below. |
| `xapiEnabled` | True for cmi5 and Tin Can. In the SCORM fixtures either xAPI.js or sendStatement.js at package root sets the flag. Merely containing a secondary manifest does not set it. |

The following are eLearnKit conventions. In SCORM 1.2 count declared SCO resources.
In SCORM 2004 count items in the selected organization that reference SCOs.
Consequently an orphan SCO affects the 1.2 flag and leaves the 2004 flag unchanged.
For AICC count assignable units. Treat cmi5 and Tin Can as a single entry point,
even when the ID arrays contain multiple entries. The flag does not assert that
each individual launch target is valid.

I/O and adapter failures must fail the process. A package error is a normal response
and must allow the next request to run.

## Family rules for the current cases

The new format-specific maps below are sparse. Include only entries backed by
the indicated declarations. Omit `timeLimitActions`, `primaryObjectives`,
`rollupActions`, `hiddenNavigation`, `localizedLaunches` and `extensions`
when they have no entries. Existing required fields keep their empty defaults.

### SCORM course metadata and launch selection

The following eLearnKit conventions apply to both SCORM families. They describe
the package summary returned by a parser. A player can make other decisions about
navigation or launching a specific item.

1. Use the organization identified by `organizations/@default` for the title and
   launch, including when it comes second. For a nonempty organization title,
   preserve it even when course LOM supplies a different title.
2. Read course LOM from manifest-level metadata. Use the first localized string
   in document order for a fallback title and description. Decode XML entities.
   Use the technical duration for `durationSeconds`. Ignore resource-level LOM
   when selecting course values.
3. Resolve `adlcp:location` inside the package. When the referenced LOM exists,
   it takes precedence over inline course LOM. A missing optional file leaves
   inline metadata available. If neither exists, keep the normal defaults.
   If external LOM parsing fails, follow the [bare ampersand repair rule](diagnostics.md).
   Incomplete XML in a present external file produces PARSE with empty diagnostic
   arrays in the supplied cases.
4. At each sibling list, try direct item references in order before descending
   into child lists in sibling order. Resolve IDs against resources independently
   of their declaration order. Keep searching after an unresolved reference or
   empty href. Retain the diagnostic on the metadata if a later launch works.
5. Return the chosen href with its query and fragment intact. Leave item
   parameters for per-item launch APIs. A dependency does not replace the parent
   launch. In these examples a dependency with no referring organization item
   still receives the orphan warning.
6. Determine marker presence from filenames alone. Never execute package files
   to read metadata. The supplied JavaScript markers raise an error if executed.

### SCORM 1.2

Use the manifest ID. Traverse the selected organization as described above to the
launchable resource, decode XML entities in its href and preserve the query string.
Key mastery scores by item ID on the original percentage scale. Return an empty
prerequisites map when absent. Once both the course title (including a
course LOM fallback) and launch resolve, an unreferenced resource adds
`ORPHANED_RESOURCE` without replacing the selected launch.

- Keep both 0 and 100 in `masteryScores`. A missing score has no entry.
- Preserve the decoded text of `adlcp:prerequisites` as a string per item.
  For example, `scale &amp; (practice | review)` becomes `scale & (practice | review)`.
- Record `adlcp:timelimitaction` in `timeLimitActions` by item ID. Keep the
  original choice of exit or continue and the message preference, including
  the space in `no message`. A timeout policy alone supplies no score.
  The parser reports completion-related settings. Only a player with learner
  state can determine whether a learner has completed or passed a SCO.

### SCORM 2004

Use the manifest ID and the shared organization and resource selection rules.
Distinguish second, third and fourth editions. Key completion thresholds by item ID.
Round measures to four decimal places, with ties away from zero. Preserve the
precision of the decimal weight. A weight outside the interval from 0 to 1
inclusive produces a parse failure.
A third-edition decimal threshold implies completedByMeasure true and weight 1.
Preserve the explicit fourth-edition measure, flag and weight. Return an empty map
when absent. Classify no sequencing as NONE, flow alone as MINIMAL, and the
90-second absolute duration limit as FULL. In the absence of stronger controls,
multiple declared SCOs yield MULTI even if one SCO is orphaned. This describes
sequencing needs separately from the count of referenced items.

For the single-SCO controls in this draft, enabled choice alone and tracked delivery
with both statuses supplied by content are MINIMAL. Disabled choice, forward-only
navigation, a positive attempt limit, a positive attempt duration, untracked delivery
and mixed status delivery are FULL. Selection once is FULL while randomization timing
never alone is NONE.

For the selected organization, preserve each setting on the item that declares
it, including a parent item with no resource. Use item IDs as the keys.

| Field | Source and behavior |
| --- | --- |
| `primaryObjectives` | Read `objectiveID` from `imsss:objectives/imsss:primaryObjective` within sequencing. A secondary objective has no effect on this field. |
| `rollupActions` | Read `action` from each `imsss:rollupAction` under the item's rollup rules, in declaration order. Keep all entries without evaluating the conditions. |
| `hiddenNavigation` | Read the text of each `adlnav:hideLMSUI` under the item's presentation and navigation interface, in document order. |

The supplied primary objectives and rollup rules each require FULL sequencing.
Hiding navigation by itself keeps NONE. With flow it keeps MINIMAL. In the
[combined case](../cases/scorm2004-objective-and-rollup.json) the chapter
declares the rollup and objective while its child hides a navigation control.

### AICC

Use the course ID and title from the CRS file. Preserve AU file order for
`unitIds`. Select the first CST row whose block is `ROOT`, ignoring case.
If the CST contains no such block, use its first row. Match the selected row's
member to the AU and DES system IDs. Take the launch file name and description
from these matching rows, regardless of their positions in the two tables.
Compare [reordered AU rows](../cases/aicc-unit-order.json) with
[reordered CST rows](../cases/aicc-structure-order.json).

Join CST members by AU system ID. For each CST row with prerequisites, emit
one record in CST order with the member's unit ID, postfix tokens and optional
IDs in encounter order. A prerequisite does not change the package launch. A star immediately before an identifier marks an optional reference. A separated star leaves it mandatory. NOT binds before AND, then OR.
Parentheses override that order. Compare [ungrouped](../cases/aicc-expression.json)
and [grouped](../cases/aicc-grouped.json) expressions.

For complete JSON, apply section defaults only from `[Course_Behavior]`.
The selected AU supplies both the launch file and its `web_launch` parameters.
For compatibility, strip a trailing percent sign from an AICC mastery score
before testing its numeric value. Divide values greater than one by 100 and
retain values at or below one. In particular, both `1%` and `1` serialize as
`1.0` in the normalized field. This rule records existing parser behavior.
The maximum point score does not participate. Extra CST columns retain their original header spelling.
A malformed optional prerequisite table produces a parse failure.

### cmi5

Use course metadata and the first AU URL. Preserve AU ID order, key moveOn values
and mastery scores by AU ID. Map `Passed`, `Completed`, `CompletedAndPassed`,
`CompletedOrPassed` and `NotApplicable` to `PASSED`, `COMPLETED`,
`COMPLETED_AND_PASSED`, `COMPLETED_OR_PASSED` and `NOT_APPLICABLE`
respectively. Keep scores on the unit interval, including 0, 1 and fractional
values. Omit missing scores from the map. Absent context templates yield null at course level and an empty
map at AU level.

### Tin Can (xAPI)

Use the first activity for the ID, type, first name, description and launch. Keep all
activity IDs in document order. A missing first launch fails even if a later activity
has one. For localized names use `und` for a missing language and the last value
for a repeated language tag.

If the first activity has more than one `launch`, also return `localizedLaunches`
using the same language keys and replacement rule. Preserve the first launch
as `launchUrl` even if its language appears again. Decode entities once and
preserve query strings and fragments.

#### eLearnKit text extensions

The following XML vocabulary is an eLearnKit convention specific to this
contract. It makes no requirement of other Tin Can producers.

```xml
<elk:extensions xmlns:elk="https://elearnkit.dev/ns/tincan">
  <elk:extension key="https://example.org/level">basic</elk:extension>
</elk:extensions>
```

Read this container directly on the first activity. Populate `extensions`
with the IRI in each `key` attribute and the element's decoded text. Trim
surrounding XML whitespace from keys and values. Preserve letter case and
internal spaces. The last occurrence of a repeated key wins within that activity.
An extension on another activity contributes nothing. An IRI is a key and
requires no network access.

## Additional package rules

- For the supplied pairs of valid manifests, select SCORM 1.2 over cmi5, cmi5
  over AICC, and AICC over Tin Can. Return metadata only from the selected package.
- An IMS manifest alone does not establish a SCORM version. If malformed XML
  prevents identifying the version, return DETECTION. A recognized SCORM version
  with an unresolved launch reference yields PARSE.
- Keep a zero SCORM 1.2 mastery score. For a prerequisite on the second item,
  map its ID to the prerequisite expression and keep the first item's launch.
- For SCORM 2004 attempt duration limits, use the time component of an ISO
  period. In the [combined case](../cases/scorm2004-calendar-duration.json),
  `P1Y2M3DT4M5.25S` contributes 245.25 seconds and sets the level to FULL.
  A [date-only period](../cases/scorm2004-day-duration.json) contributes zero
  seconds and by itself keeps the sequencing level at NONE.
- AICC textual OR, AND and NOT have the same precedence as their symbolic forms.
- For the cmi5 contextTemplate extension, preserve course and unit objects separately.
  The unit map uses the AU ID. This extension is specific to the eLearnKit contract.
- Decode XML entities exactly once in Tin Can names and preserve Unicode text.

## Fourth-edition facts in protocol 4

Draft 9 revises the full record under the pre-1.0 version policy. The request
and envelope are unchanged. Apply the following additional bindings only when
metadata.moduleEditionType is SCORM_2004_4TH_EDITION. The prefix `fourth:` on
a binding type selects this scope. Read each source independently from XML
before applying defaults or converting durations. Include every new key on
each present model. An authored null means the attribute was omitted.
Preserve absent groups as null, XML order, negation, target IDs, collection
definitions, IDRef and local overrides separately. Do not merge definitions.

| Present model | Authored value | Effective fourth-edition value |
| --- | --- | --- |
| data.mapList entry | authoredReadSharedData, authoredWriteSharedData | effectiveReadSharedData and effectiveWriteSharedData each default independently to true (CAM §3.4.1.19, CAM-3-37) |
| pre, exit or post ruleConditions | authoredConditionCombination | effectiveConditionCombination defaults to all (CAM-5-11) |
| rollupConditions | authoredConditionCombination | effectiveConditionCombination defaults to any (CAM-5-20) |
| limitConditions | authoredAttemptAbsoluteDurationLimit, authoredAttemptExperiencedDurationLimit, authoredActivityAbsoluteDurationLimit, authoredActivityExperiencedDurationLimit | Keep the XML attribute string exactly as decoded, including calendar components and fractional digits (RTE §4.2.15 for the attempt maximum) |

Explicit values win, including false and XML 0. XML 1 means true. An item without a map
has no permissions. Of these durations, fourth-edition CAM defines the
attempt absolute maximum. The other three are extension inputs. Do not resolve calendars or enforce limits. The legacy
numeric projection still governs sequencing classification and indicators.
For example, [P1M](../cases/scorm2004-facts-base.json) and
[PT0S](../cases/scorm2004-facts-zero.json) both contribute zero.

Keep the old readSharedData, writeSharedData and conditionCombination values
for compatibility, including legacy false for an omitted write and any for
an omitted sequencing combination. Use the effective fields for fourth-edition
decisions. If a required key is missing, decline intake and report its path.
A legacy false, any or numeric zero cannot establish authorship. Never infer
a missing attribute from its projected value.

### Draft 10 source fields

Use the fourth-edition scope above. Paths start at an item or a sequencing
definition (including organization, item and collection). Every new property
must exist on a present model. Null means omission. The one boolean is decoded
from true/false or 1/0. Strings preserve the XML decoder's text before numeric
conversion, URL decoding or normalization. Never fill in a missing key from a
rounded value. Reject incomplete evidence with the property path.

| Parent | Required addition | Existing projection |
| --- | --- | --- |
| completionThreshold | authoredText (string or null for no nonblank scalar) | Legacy scalar supplies a minimum |
| completionThreshold | authoredCompletedByMeasure (boolean or null) | completedByMeasure is a boolean |
| completionThreshold | authoredMinProgressMeasure (string or null) | minProgressMeasure rounds to four places |
| completionThreshold | authoredProgressWeight (string or null) | progressWeight retains decimal precision but can lose spelling and explicit default presence |
| objectives.primaryObjective and objectives.objectiveList[] | authoredMinNormalizedMeasure (string or null) | minNormalizedMeasure is a binary floating-point projection |
| sequencingRules pre, exit and post ruleConditions.ruleConditionList[] | authoredMeasureThreshold (string or null) | measureThreshold rounds to four places or is null for invalid or out-of-range text |
| rollupRules | authoredObjectiveMeasureWeight (string or null) | objectiveMeasureWeight is a binary floating-point projection defaulting to 1 |
| rollupRules.rollupRuleList[] | authoredMinimumPercent (string or null) | minimumPercent uses decimal string formatting with scale, default 0 |
| IMS mapInfo[] and ADL mapInfoList[] | authoredTargetObjectiveID (string or null) | targetObjectiveID collapses whitespace including encoded space, tab, LF and CR |

These are the decimal controls in the sequencing and threshold bindings.
Rollup conditions have no measureThreshold. Counts are integers. LOM,
duration and other formats are outside this change. Retain protocol 3 and
metadata.completionThresholds as derived values without the new properties.

**Precision.** CAM pp. 5-11 and 5-18, SN Tables 3.10a and 4.2.1.2a and RTE
§4.2.20 describe input precision. The four-place half-away-from-zero projection
is parser policy. It does not specify rounding at an intermediate comparison.
SN §3.4.2 Table 3.4.2a uses strict greater/less comparisons (W13–14).
RB.1.4 includes equality for proportions (R10). Keep the source even when a
binary conversion or four-place projection would make two inputs equal.
The IMS measure type is decimal in [-1,1]. Percent, weight and both ADL
threshold decimals are in [0,1]. The supplied fourth-edition XML schemas impose
range facets without a fractionDigits facet. Long decimals exercise the binding,
without asserting arbitrary runtime precision requirements. The exponent-form
precise-weight fixture is a legacy parser input outside XML Schema decimal.
The invalid weight fails parsing. Invalid rule text and out-of-range measures
remain visible with null normalized values. Do not use invalid text for decisions.

**Threshold provenance.** An absent element stays null. An empty element has
all four authored values null. Attribute declarations default to false, 1 and
1 respectively (CAM-3-35, T01–02). Only a true switch enables a minimum.
A scalar alone enables the legacy minimum (RTE §4.2.4.1 note, T03–04,
threshold cases t-default, t-disabled, t-min and t-legacy). For mixed input
preserve the scalar but use the attributes and their defaults. This is parser
policy. A false switch always wins. The third-edition scalar keeps its old shape.

**Whole groups.** CAM §5.1.13 CAM-5-44 (K01, Y01) permits a definition and
a local reference. Retain ID, IDRef and both ordered sources independently.
A null local group permits inheritance. An object replaces that entire group.
Do not merge lists. Empty controlMode, sequencingRules, limitConditions,
auxiliaryResources, rollupRules, randomizationControls, deliveryControls,
constrainChoiceConsiderations (XML constrainedChoiceConsiderations) and
rollupConsiderations retain their default or empty objects. A declared or
referenced deliveryControls group contributes to deliveryControlOverrides
even when all values equal the defaults. The derived list cannot identify
the source. Mandatory IMS primaryObjective and ADL objective/mapInfo children
make empty objectives and adlObjectives invalid. The permissive parser preserves
these objects. Apply the separate [structural check](../schemas/objective-groups.json)
to each sequencing object for intake diagnostics. A parsed record alone
does not certify schema validity.

**Objective identity and permissions.** Keep each local objectiveID and the
ordered maps on its own parent. Match identifiers exactly and use
authoredTargetObjectiveID for identity. Preserve escaped delimiters such as
%2F even in the legacy target. Encoded whitespace can still collapse in
targetObjectiveID and globalObjectiveIds. Never use the derived ID list for joins.

- On objectives.primaryObjective.mapInfo[] and objectives.objectiveList[].mapInfo[]
  only read/write SatisfiedStatus and NormalizedMeasure are applicable
  (CAM §5.1.7.1.2, G01). Ignore the legacy CompletionStatus pair here.
- On adlObjectives.objectiveList[].mapInfoList[] only read/write CompletionStatus,
  ProgressMeasure, RawScore, MinScore and MaxScore are applicable (CAM §5.1.12.1.1,
  G19 and G37). Join by objectiveID even if the target differs.
- The existing effective flags suffice. Each applicable read defaults to true,
  each write to false. An absent map or family grants nothing. XML
  numeric flags have the same meanings as their word forms. These maps have
  no relationship to shared-data permissions. Reject unresolved or duplicate
  local identities and conflicting sources before use (SN §3.10.3, G40,
  score_map cases map-read-default and map-write-raw). The duplicate,
  unresolved and standalone ADL probes deliberately preserve invalid joins.

**Compatibility.** Strict byte consumers can pipe canonical JSON Lines through
`python3 runner/draft9.py` or `python3 runner/draft8.py`. Both preserve number
tokens. The runner compares unmodified draft 11 output. These projections
remove new fields. They do not reproduce implementation-specific errors on
previously uncovered inputs. Java formerly rejected numeric map and threshold
flags and let mixed text override the flag, affecting both protocols. Other
implementations differed on rollup percentage formatting, exact rule range
checks, escaped targets and the list of default-valued delivery overrides.
The previous corpus retains all original summary values and projected bytes.

### Draft 11 XML lexical forms

In SCORM 2004, read each local and collection definition independently.
For `xs:boolean` attributes, `0` means `false` and `1` means `true`.
Omission retains the schema default. The IMS sequencing schemas
(`imsss_v1p0control`, `delivery`, `rollup` and `random`) and
`adlseq_v1p3.xsd` define these defaults.

| Group | True by default | False by default |
| --- | --- | --- |
| controlMode | choice, choiceExit, useCurrentAttemptObjectiveInfo, useCurrentAttemptProgressInfo | flow, forwardOnly |
| deliveryControls | tracked | completionSetByContent, objectiveSetByContent |
| rollupRules | rollupObjectiveSatisfied, rollupProgressCompletion | |
| randomizationControls | | reorderChildren |
| constrainedChoiceConsiderations | | preventActivation, constrainChoice |
| rollupConsiderations | measureSatisfactionIfActive | |

The IMS rollup schema uses `percentType` for minimumPercent (default 0)
and `weightType` for objectiveMeasureWeight (default 1). Both restrict
`xs:decimal` to [0,1] in `imsss_v1p0util.xsd`. Ignore surrounding XML
whitespace for numeric conversion. Keep the scale of minimumPercent.
For fourth edition, preserve the entire XML-decoded attribute value,
including surrounding whitespace, in authoredMinimumPercent and
authoredObjectiveMeasureWeight. Second and third editions use the same
lexical rules for these rollup attributes and omit both authored fields.

## Open areas

Additional parser options, arbitrary nesting, cloud-specific adapters, exhaustive validation rules and
runtime sequencing remain open. The [API profile](capabilities.md) covers explicit provider sizes. Default package byte size is excluded until a common rule
defines the files to count independently of compression and optional storage metadata.
See the [feature inventory](coverage.md) for specific gaps and examples.

## XML binding table

[The field table](../bindings/xml.json) describes mappings used to construct
nested manifest objects. Each model maps a JSON property to an array containing
the XML source name, value type and default. A source of `#` reads element text.
Match field source names against XML local names without regard to ASCII case
after identifying the namespace and model. For example, the XML element
`masteryscore` maps to `masteryScore`. A sequencing object can contain two
elements named `objectives`. Bind the one in an ADL sequencing namespace
(`http://www.adlnet.org/xsd/adlseq_*`) to adlObjectives and the IMS one to
objectives. Its table source `adlObjectives` names the element after this step. SCORM 2004 component metadata has only
`location` and `lom`. Schema and version belong to the manifest metadata model.
A leading `*` on a type collects repeated elements in document order. Other
types select nested models or conversions for scalars, durations, localized
strings, vocabulary, completion thresholds and context templates. Missing
fields retain their declared default. The complete records also cover derived
values, external metadata, format-specific overrides and validation that cannot
be described by a field table alone.

The optional [generator](../bindings/generate.py) writes a native table to
standard output. Run `python3 bindings/generate.py python` or
`python3 bindings/generate.py typescript` from this repository. Compare the
output to the library's bundled table when updating its specification pin.
No runtime access to the specification is necessary.

## Interoperability cases added in draft 0.6

- SCORM duplicate diagnostics compare manifest, organization and resource
  identifiers. [Repeated item IDs](../cases/scorm12-shared-item-id.json)
  and [item versus manifest IDs](../cases/scorm2004-manifest-item-id.json)
  alone produce no error. A referenced asset can itself depend on another
  asset. Only item references prevent an orphan warning.
- The complete record preserves [child manifests](../cases/scorm2004-submanifest.json),
  file metadata, sequencing definitions, auxiliary resources and the
  [LOM package properties](../cases/scorm12-lom-properties.json). A root-level
  ZIP has an empty internal path. If an implementation accepts a ZIP wrapped
  in one directory, its internal directory name appears in fatal title messages.
- AICC appends nonblank web launch parameters once, using an ampersand if
  [the launch URL already has a query](../cases/aicc-launch-query.json).
- cmi5 lists only direct block IDs in the derived array, while preserving
  [nested units](../cases/cmi5-nested-blocks.json) and objective references.
- Preserve [escaped Tin Can extension text](../cases/tincan-extension-escaped.json)
  and localized descriptions in the full activity record.

### Launch fragments and completion scores

In [AICC launch strings](../cases/aicc-launch-fragment.json), append the web
launch parameters to the complete file name, including any fragment. Both the
summary and the serialized manifest preserve that ordering.

For the package behavior field `thresholdScoreForCompletion`, an empty value
maps to null. Preserve the authored decimal scale and nonzero sign, including
values outside the binary floating-point range. Zero has no negative sign.
Invalid syntax or a scale outside the signed 32-bit range produces PARSE.
