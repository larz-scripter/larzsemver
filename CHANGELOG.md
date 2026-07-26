# Changelog

## 0.1.0
First release. Pure Python, zero dependencies.
- Version.parse (major.minor.patch-prerelease+build) with strict validation.
- Full SemVer 2.0.0 precedence (numeric + pre-release ordering; build ignored),
  comparison operators, sort_versions, bump_major/minor/patch.
- satisfies(version, range): =/>/>=/</<=, ^, ~, x-ranges (1.2.x), *, space AND,
  || OR; max_satisfying(). 18 tests incl. the semver.org precedence chain.
