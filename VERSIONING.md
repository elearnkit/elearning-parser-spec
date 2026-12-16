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
2. Review the expected results independently of current library behavior. Conformance
   reports can identify adoption work. A mismatch in an existing implementation does
   not block a contract correction. Version incompatible adapter protocols separately.
3. After approval, merge the reviewed change. For a release, verify the checks on that
   exact commit and create the matching version tag. Tag CI validates the tag and checks
   the corpus and runner. Draft commits can be evaluated directly without a release.
4. Each library pins the action by full commit SHA. Review upgrade PRs against the changelog,
   run native tests and require shared conformance before adopting a pin. Record the
   supported spec version and commit in library release notes. A library may retain its
   existing pin while adopting new behavior.

## Reading the report

The generic runner reports passed/total comparisons for each family at the tested
implementation revision. Each package contributes four comparisons from draft 0.5 onward, and two on older drafts. Negative cases
count toward the family of their input. Unidentified inputs are grouped under Detection.
Mixed packages count toward the selected family. JSON reports record failures by case
and form. A missing report or failed process cannot establish compatibility.

The optional composite action expects the consuming repository to supply
`scripts/check-parser-spec.sh`. It passes the specification directory as the sole
argument. The library owns runtime setup and the adapter invocation.
