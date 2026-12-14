# Diagnostic catalog

These codes describe eLearnKit outcomes for the included inputs. A code can be
fatal or recoverable depending on whether a usable launch remains. Compare the
[single broken launch](../cases/scorm2004-no-launch.json) with a
[broken second launch](../cases/scorm2004-missing-href.json). Both return
`SCORM2004_MISSING_LAUNCH_URL`. Only the second result includes metadata.

| Error codes | Trigger and result |
| --- | --- |
| `SCORM12_MISSING_TITLE`, `SCORM2004_MISSING_TITLE` | Missing organization title prevents returning course metadata. |
| `SCORM12_MISSING_LAUNCH_URL`, `SCORM2004_MISSING_LAUNCH_URL` | Fail if the only launch cannot resolve. Report an error on a second referenced SCO lacking an href and retain the first launch. |
| `SCORM12_INVALID_DEFAULT_ORG`, `SCORM2004_INVALID_DEFAULT_ORG` | An unknown default organization leaves a usable first organization in these packages. Include its metadata. |
| `SCORM12_MISSING_RESOURCE_REF`, `SCORM2004_MISSING_RESOURCE_REF` | Each unresolved later item contributes one error. Keep the earlier resolved launch. |
| `DUPLICATE_IDENTIFIER` | Reusing the manifest ID as a resource ID reports one error while preserving the course. |
| `AICC_MISSING_TITLE` | An empty CRS course title prevents returning metadata. |
| `CMI5_MISSING_TITLE`, `CMI5_MISSING_LAUNCH_URL` | Missing course title or sole AU URL prevents returning metadata. |
| `XAPI_MISSING_TITLE`, `XAPI_MISSING_LAUNCH_URL` | Require the first activity's own name and launch. Later activities cannot supply them. |

The warning `ORPHANED_RESOURCE` denotes a declared resource with no referring item.
Return it alongside unrelated errors if both occur. The
[mixed example](../cases/scorm12-mixed-diagnostics.json) preserves the first launch,
a missing reference error and an orphan warning.

Malformed cmi5 or Tin Can XML and a present but malformed external SCORM LOM file
yield PARSE with empty arrays in these cases. A missing optional LOM file by itself
does not produce a diagnostic. Resource dependencies do not count as referring
items when checking for orphaned resources.
An unreadable IMS manifest yields DETECTION because the version cannot be identified.
Never invent a validation code from an exception message.
