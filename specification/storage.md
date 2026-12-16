# File access profile (draft)

A parser advertising this profile must expose a public entry point for caller-owned
storage. An application can supply a package root, recursive directory listing,
existence lookup and a fresh binary stream per requested file. Use the language's
native I/O and error conventions. Providers may offer asynchronous operations.

## Paths and ownership

Use exact, package-relative names with forward slashes. The empty directory lists
the package recursively. Listing and opening use the same relative names. The
provider resolves the storage prefix. To construct a storage key, prepend a
nonempty root and a slash. A leading slash in an explicit key bypasses the root
and is removed. This key helper does not authorize opening unlisted references.
Batch existence checks must have a fallback using individual lookups. Provider
caches, prefetch and total size are optional. Unknown size must allow parsing.

Treat each listing as a snapshot. Do not fetch a manifest reference absent from
it. Avoid fetching media, marker bodies or unrelated XML. Release each opened
stream on success and failure. The caller retains ownership of the provider.
Return normal parser diagnostics for course errors and propagate provider I/O
failures separately. Protocol 4 output remains byte identical for the same root.

## Recording adapter

Run `python3 runner/storage.py <command> [args...]` independently of the path
runner. Each UTF-8 JSON line is an array containing the root, a dictionary of
relative names to byte arrays, a nullable name whose open must fail with an
I/O error, and an options object. Support `maxManifestSize` and
`calculateModuleSize` as defined in the [API profile](capabilities.md).
The recording provider reports the sum of uncompressed file lengths. Construct a recording provider and invoke the public parser. Reply
with one LF-terminated array containing the complete protocol 4 JSON **string**
(or null on provider failure) and the ordered list of actual opens, including
failed attempts. Do not read fixtures or expected results from the adapter.

The runner exercises the full corpus under a nonempty Unicode root, adds unrelated
entries, checks external LOM reads and injects a failing manifest open. Validate
the remaining API requirements, including stream closure and batch behavior,
in each library's native tests. A path-only result cannot establish this profile.

## Registry and cache requests

The optional boolean fields below are instructions to the recording adapter.
They select the public API used by the test.

- With `registry`, run a fresh default registry over the recording provider.
  Return its complete JSON output and record all opens, including detection.
  Without caching, detection and parsing may open the same required file again.
- With `cache`, wrap the provider in a fresh bounded cache. Parse twice, require
  identical results. Completed bodies that still fit in the cache must not be
  reopened. Reads interrupted by a byte limit must be retried. Report every
  underlying open across both passes. Include fatal package responses.
  For the successful external LOM cache check, consume the two small bodies
  through EOF and retain both entries. This controlled case checks warm reuse.
  Other traces can include repeat opens because an early parser exit may
  leave a body incomplete. A zero manifest limit can result in one buffered
  read or two interrupted reads, depending on when the cache sees EOF.
- With both `cache` and `clear`, invalidate the cache after the second pass,
  then parse again. The manifest and external LOM must each be opened twice
  across the three passes.

A cache is scoped to one provider and package version. Use separate keys for
listings, existence checks and contents. Cache negative existence answers.
Evict least recently used entries when a bound is exceeded. The byte budget
covers retained bodies. A body exceeding the budget remains readable. Never
retain a failed or partially consumed stream. Reopen cached content at the start.
Native tests exercise eviction, failed reads, cancellation and byte limits.
