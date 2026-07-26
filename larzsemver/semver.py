"""Semantic Versioning 2.0.0 - parse, compare, and match ranges.

Parse ``1.2.3-rc.1+build``, compare versions by the exact SemVer precedence rules
(including the fiddly pre-release ordering), sort them, bump them, and test whether
a version satisfies a range like ``^1.2.0`` or ``>=1.2.0 <2.0.0``. Pure Python.

    from larzsemver import Version, satisfies

    Version.parse("1.2.3") < Version.parse("1.10.0")     # True
    satisfies("1.5.2", "^1.2.0")                          # True
    satisfies("2.0.0", "^1.2.0")                          # False
"""

import re

_RE = re.compile(
    r"^(?P<major>0|[1-9]\d*)\.(?P<minor>0|[1-9]\d*)\.(?P<patch>0|[1-9]\d*)"
    r"(?:-(?P<pre>[0-9A-Za-z.-]+))?"
    r"(?:\+(?P<build>[0-9A-Za-z.-]+))?$")


class SemVerError(ValueError):
    """A version or range string is invalid."""


def _cmp(a, b):
    return (a > b) - (a < b)


class Version(object):
    def __init__(self, major, minor, patch, prerelease=(), build=()):
        self.major = int(major)
        self.minor = int(minor)
        self.patch = int(patch)
        self.prerelease = tuple(prerelease)
        self.build = tuple(build)

    @classmethod
    def parse(cls, text):
        m = _RE.match(str(text).strip())
        if not m:
            raise SemVerError("invalid semantic version: %r" % text)
        pre = tuple(m.group("pre").split(".")) if m.group("pre") else ()
        build = tuple(m.group("build").split(".")) if m.group("build") else ()
        return cls(m.group("major"), m.group("minor"), m.group("patch"), pre, build)

    # -- comparison (build metadata ignored, per spec) --------------------

    def _key(self):
        return (self.major, self.minor, self.patch)

    def _compare(self, other):
        c = _cmp(self._key(), other._key())
        if c:
            return c
        # a version WITHOUT prerelease is greater than one WITH
        if self.prerelease and not other.prerelease:
            return -1
        if not self.prerelease and other.prerelease:
            return 1
        if not self.prerelease and not other.prerelease:
            return 0
        return self._compare_pre(other.prerelease)

    def _compare_pre(self, other_pre):
        for a, b in zip(self.prerelease, other_pre):
            an, bn = a.isdigit(), b.isdigit()
            if an and bn:
                c = _cmp(int(a), int(b))
            elif an != bn:
                c = -1 if an else 1        # numeric identifiers < alphanumeric
            else:
                c = _cmp(a, b)
            if c:
                return c
        return _cmp(len(self.prerelease), len(other_pre))   # more fields = higher

    def __eq__(self, other):
        return isinstance(other, Version) and self._compare(other) == 0

    def __lt__(self, other):
        return self._compare(other) < 0

    def __le__(self, other):
        return self._compare(other) <= 0

    def __gt__(self, other):
        return self._compare(other) > 0

    def __ge__(self, other):
        return self._compare(other) >= 0

    def __hash__(self):
        return hash((self.major, self.minor, self.patch, self.prerelease))

    # -- bump --------------------------------------------------------------

    def bump_major(self):
        return Version(self.major + 1, 0, 0)

    def bump_minor(self):
        return Version(self.major, self.minor + 1, 0)

    def bump_patch(self):
        return Version(self.major, self.minor, self.patch + 1)

    def __str__(self):
        s = "%d.%d.%d" % (self.major, self.minor, self.patch)
        if self.prerelease:
            s += "-" + ".".join(self.prerelease)
        if self.build:
            s += "+" + ".".join(self.build)
        return s

    def __repr__(self):
        return "Version(%r)" % str(self)


def _coerce(v):
    return v if isinstance(v, Version) else Version.parse(v)


# -- ranges ----------------------------------------------------------------

def _match_comparator(version, comp):
    comp = comp.strip()
    if comp in ("", "*", "x", "X"):
        return True
    for op in (">=", "<=", ">", "<", "==", "="):
        if comp.startswith(op):
            target = Version.parse(comp[len(op):].strip())
            c = version._compare(target)
            return {">=": c >= 0, "<=": c <= 0, ">": c > 0, "<": c < 0,
                    "==": c == 0, "=": c == 0}[op]
    if comp.startswith("^"):
        base = Version.parse(comp[1:])
        upper = (base.bump_major() if base.major > 0 else
                 (base.bump_minor() if base.minor > 0 else base.bump_patch()))
        return version >= base and version < upper
    if comp.startswith("~"):
        base = Version.parse(comp[1:])
        return version >= base and version < base.bump_minor()
    # x-ranges like 1.2.x / 1.x / 1
    if "x" in comp.lower() or comp.count(".") < 2:
        parts = comp.replace("X", "x").split(".")
        lower = [int(p) if p not in ("x", "") else 0 for p in parts]
        while len(lower) < 3:
            lower.append(0)
        base = Version(*lower[:3])
        if parts[0] in ("x", ""):
            return True
        if len(parts) == 1 or parts[1] in ("x", ""):
            return version >= base and version < base.bump_major()
        return version >= base and version < base.bump_minor()
    return version == Version.parse(comp)


def satisfies(version, spec):
    """Whether ``version`` satisfies ``spec``. Supports ``=``/``>``/``>=``/``<``/
    ``<=``, ``^``, ``~``, x-ranges (``1.2.x``), ``*``, space-separated AND, and
    ``||`` OR."""
    version = _coerce(version)
    for or_clause in spec.split("||"):
        if all(_match_comparator(version, c) for c in or_clause.split()):
            return True
    return False


def sort_versions(versions, reverse=False):
    return sorted((_coerce(v) for v in versions), reverse=reverse)


def max_satisfying(versions, spec):
    """The highest version in ``versions`` that satisfies ``spec``, or None."""
    ok = [_coerce(v) for v in versions if satisfies(v, spec)]
    return max(ok) if ok else None
