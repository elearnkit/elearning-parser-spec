# Diagnostic catalog

These codes describe eLearnKit outcomes for the included inputs. A code can be
fatal or recoverable depending on whether a usable launch remains. Compare the
[single broken launch](../cases/scorm2004-no-launch.json) with a
[broken second launch](../cases/scorm2004-missing-href.json). Both return
`SCORM2004_MISSING_LAUNCH_URL`. Only the second result includes metadata.

## Structured diagnostics

Protocol 3 pairs each validation code with a severity and source filename.
For example, [a missing AICC title](../cases/aicc-renamed-no-title.json)
in a package whose course file is named `compass.crs` yields

```json
{
  "error": "PARSE",
  "errors": ["AICC_MISSING_TITLE"],
  "warnings": [],
  "diagnostics": [
    {"code": "AICC_MISSING_TITLE", "severity": "ERROR", "location": "compass.crs"}
  ]
}
```

Locations in this draft identify the manifest at the package root. Use
`imsmanifest.xml` for either SCORM edition, the selected CRS filename for AICC,
`cmi5.xml` for cmi5 and `tincan.xml` for Tin Can. Neither extraction paths nor
ZIP names belong in the response. Finer-grained positions remain open.

Place errors before warnings, in the same order as their respective code arrays.
In [the repeated-warning case](../cases/scorm12-repeated-warnings.json) a single
error precedes two identical warning records. Keep both records. When the two
code arrays are empty, return an empty `diagnostics` array even on failure.

## Codes and recovery

| Error codes | Trigger and result |
| --- | --- |
| `SCORM12_MISSING_TITLE`, `SCORM2004_MISSING_TITLE` | Fail when neither the selected organization nor course LOM supplies a title. |
| `SCORM12_MISSING_LAUNCH_URL`, `SCORM2004_MISSING_LAUNCH_URL` | Fail if no course launch resolves. When a launch resolves, retain it and report any referenced SCO lacking an href. |
| `SCORM12_INVALID_DEFAULT_ORG`, `SCORM2004_INVALID_DEFAULT_ORG` | An unknown default organization leaves a usable first organization in these packages. Include its metadata. |
| `SCORM12_MISSING_RESOURCE_REF`, `SCORM2004_MISSING_RESOURCE_REF` | Each unresolved later item contributes one error. Keep the earlier resolved launch. |
| `DUPLICATE_IDENTIFIER` | Reusing the manifest ID as a resource ID reports one error while preserving the course. |
| `AICC_MISSING_LAUNCH_URL` | The ROOT member has no launch filename. |
| `AICC_MISSING_TITLE` | An empty CRS course title prevents returning metadata. |
| `CMI5_MISSING_TITLE`, `CMI5_MISSING_LAUNCH_URL` | Missing course title or sole AU URL prevents returning metadata. |
| `XAPI_MISSING_TITLE`, `XAPI_MISSING_LAUNCH_URL` | Require the first activity's own name and launch. Later activities cannot supply them. |

The warning `ORPHANED_RESOURCE` denotes a declared resource with no referring item.
Return it alongside unrelated errors when resource validation runs.

SCORM 1.2 first resolves the course title. Prefer the selected organization's
title and fall back to the [course LOM title](../cases/scorm12-fallback-lom.json).
If neither supplies a title, stop with only `SCORM12_MISSING_TITLE`.
Otherwise, follow the selected organization's item references in traversal
order, including nested items.
Use the first referenced resource with a nonempty href as the course launch.

- If no course launch resolves, stop before resource validation. Return only
  `SCORM12_MISSING_LAUNCH_URL`, as in the
  [missing launch example](../cases/scorm12-mixed-resource-after.json).
- If another item supplies the course launch, a referenced SCO without an
  href still produces `SCORM12_MISSING_LAUNCH_URL`. Keep the metadata and
  continue resource validation, including any orphan warnings. See the
  [later launch example](../cases/scorm12-later-href.json).

The
[mixed example](../cases/scorm12-mixed-diagnostics.json) preserves the first launch,
a missing reference error and an orphan warning.

Malformed cmi5 and Tin Can XML yield PARSE with empty arrays in these cases.
For external SCORM LOM only, retry a failed XML parse once after escaping
bare ampersands outside CDATA. Preserve existing entity references and the
contents of CDATA sections. The [repair case](../cases/scorm12-lom-cdata.json)
shows this exception. If parsing still fails, return PARSE with empty arrays. A missing optional LOM file by itself
does not produce a diagnostic. Resource dependencies do not count as referring
items when checking for orphaned resources.
An unreadable IMS manifest yields DETECTION because the version cannot be identified.
Never invent a validation code from an exception message.
