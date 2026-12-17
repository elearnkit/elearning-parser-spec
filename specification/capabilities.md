# Independent parser operations (draft)

For a decoded package, provide standalone format detection, metadata extraction
without recoverable validation, and validation. Detection identifies a format
without requiring a launchable package. Detection alone does not guarantee that
a course can be parsed. Use the existing canonical module type names.

On success, metadata extraction and validation must each preserve the exact
bytes of their corresponding protocol 4 object. Fatal errors preserve the entire
protocol 4 error response, including validation when present. A caller must be
able to distinguish skipped validation from a successful validation result.

Run `python3 runner/capabilities.py <adapter> [args...]`. Each UTF-8 JSON line
maps package-relative names to decoded text. Return one LF-terminated array
containing the detected type (or null), metadata JSON string and validation
JSON string. Call each public operation individually. The runner checks detection
only when the expected protocol 4 response identifies a type. For both other operations it checks
every record, retaining the original numeric spelling and field order.

## Options

Options are per invocation. Defaults preserve existing responses. An explicit
`maxManifestSize` is an inclusive nonnegative byte count for the selected XML
manifest. Decoded text uses its UTF-8 length. The limit does not raise the
provider's aggregate metadata budget. Reject over-limit manifests with a PARSE
error before loading external metadata. AICC tables retain their existing limits.

For a SCORM package with `calculateModuleSize` enabled and a provider that knows
its total uncompressed size, return that byte count in `sizeOnDisk`. Retain -1
for unknown sizes or disabled calculation. Never fetch media to estimate the
size. The [storage runner](storage.md) checks both options using a recording
provider. These checks cover option settings beyond the defaults in the shared fixtures.

## Detector and parser registration

A registry owns its registrations. Default detectors run in descending priority
order, with SCORM at 100, cmi5 at 90, AICC at 80 and Tin Can at 40. Preserve
registration order for equal priorities. A detector can decline a package.
Stop at the first match, and propagate detector failures. Removing a detector
by its registration handle returns whether it was present. Listing plugins must
not expose a mutable registry.

A module type has one parser. Registering a parser for an existing type replaces
the previous parser. If no detector matches or the selected type has no parser,
report a detection failure. Never fall back to another parser after selection.
Custom parsers receive the provider and current options. The application's
custom type names are outside the canonical protocol 4 type set.

Native tests cover registration, priority, stable ties, replacement, removal,
failure and isolation. The storage runner checks default registry dispatch for
every record whose expected protocol 4 response contains metadata.
