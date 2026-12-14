# Version and compatibility policy

The specification and libraries have separate version numbers. The single line in
[VERSION](VERSION) identifies the contract. Use `X.Y.Z-draft.N` for review drafts
(starting at 1) and `X.Y.Z` for releases. A final release follows every draft of
the same version. Tags have a leading `v` and must match the file exactly.

| Change | Version after 1.0 |
| --- | --- |
| Remove a field, change a required result, or change the wire protocol incompatibly | Major |
| Extend behavior with new cases or backward-compatible features | Minor |
| Fix wording or tooling without changing required behavior | Patch |

Before 1.0, incompatible proposals require a new minor version or a new draft of
the unreleased target. Describe every change to expected behavior in the changelog.
Keep earlier tags immutable. Adding a case can reveal a missing implementation even
when the adapter protocol stays compatible.

## Review and adoption

1. Document the intended behavior and supply minimal original fixtures and expected
   responses. Bump VERSION and update CHANGELOG.md together. CI checks version ordering
   against the PR base, including for changes to schemas, fixtures, cases, the contract
   or the comparison runner. Reviewers decide the appropriate level.
2. Inspect the candidate compatibility report. If behavior changes intentionally, coordinate
   adapter changes first so that published versions continue working. Use a separate
   version of the protocol for incompatible adapters.
3. After approval, merge the reviewed change. For a release, verify the checks on that
   exact commit and create the matching version tag. Tag CI validates the tag and reruns
   compatibility. Draft commits can be evaluated directly without a release.
4. Each library pins the action by full commit SHA. Review upgrade PRs against the changelog,
   run native tests and require shared conformance before adopting a pin. Record the
   supported spec version and commit in library release notes. A library may retain its
   existing pin while adopting new behavior.

## Reading the report

The [compatibility workflow](https://github.com/elearnkit/parser-spec/actions/workflows/ci.yml)
runs for proposed changes, main pushes, version tags, manual runs and weekly checks.
Its summary gives passed/total comparisons for each family at the tested implementation
revision. Each package contributes two comparisons. Negative cases count toward the
family of their input. Unidentified inputs are grouped under Detection. Mixed packages
count toward the selected family. The JSON artifact records failures by case and form.
A missing report or a failed process cannot establish compatibility.

Java is the first adapter. The workflow checks the latest Java main commit and records its SHA. To add another language, provide an executable
`scripts/check-parser-spec.sh` in the library accepting the specification directory,
set up its runtime in a separate CI job and pass the adapter command to the shared runner.
Only report implementations that have actually run.
