"""larzsemver test suite - pure stdlib unittest, zero dependencies."""

import unittest

from larzsemver import SemVerError, Version, max_satisfying, satisfies, sort_versions


class TestParse(unittest.TestCase):
    def test_basic(self):
        v = Version.parse("1.2.3")
        self.assertEqual((v.major, v.minor, v.patch), (1, 2, 3))

    def test_prerelease_build(self):
        v = Version.parse("1.2.3-rc.1+build.5")
        self.assertEqual(v.prerelease, ("rc", "1"))
        self.assertEqual(v.build, ("build", "5"))

    def test_str_roundtrip(self):
        self.assertEqual(str(Version.parse("1.2.3-alpha+x")), "1.2.3-alpha+x")

    def test_invalid(self):
        for bad in ("1.2", "1.2.3.4", "v1.2.3", "01.2.3", "1.2.x"):
            with self.assertRaises(SemVerError):
                Version.parse(bad)


class TestCompare(unittest.TestCase):
    def test_numeric_precedence(self):
        self.assertLess(Version.parse("1.2.3"), Version.parse("1.10.0"))
        self.assertLess(Version.parse("1.0.0"), Version.parse("2.0.0"))
        self.assertEqual(Version.parse("1.2.3"), Version.parse("1.2.3"))

    def test_build_ignored(self):
        self.assertEqual(Version.parse("1.2.3+a"), Version.parse("1.2.3+b"))

    def test_prerelease_lower_than_release(self):
        self.assertLess(Version.parse("1.0.0-alpha"), Version.parse("1.0.0"))

    def test_spec_precedence_chain(self):
        # the exact example from semver.org section 11
        chain = ["1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta",
                 "1.0.0-beta", "1.0.0-beta.2", "1.0.0-beta.11",
                 "1.0.0-rc.1", "1.0.0"]
        versions = [Version.parse(s) for s in chain]
        self.assertEqual([str(v) for v in sorted(versions)], chain)

    def test_sort(self):
        s = sort_versions(["1.0.0", "0.9.0", "1.0.0-rc.1", "2.0.0"])
        self.assertEqual([str(v) for v in s],
                         ["0.9.0", "1.0.0-rc.1", "1.0.0", "2.0.0"])


class TestBump(unittest.TestCase):
    def test_bumps(self):
        v = Version.parse("1.2.3")
        self.assertEqual(str(v.bump_major()), "2.0.0")
        self.assertEqual(str(v.bump_minor()), "1.3.0")
        self.assertEqual(str(v.bump_patch()), "1.2.4")


class TestSatisfies(unittest.TestCase):
    def test_caret(self):
        self.assertTrue(satisfies("1.5.2", "^1.2.0"))
        self.assertTrue(satisfies("1.2.0", "^1.2.0"))
        self.assertFalse(satisfies("2.0.0", "^1.2.0"))
        self.assertFalse(satisfies("1.1.0", "^1.2.0"))

    def test_caret_zero_major(self):
        # ^0.2.3 -> >=0.2.3 <0.3.0
        self.assertTrue(satisfies("0.2.9", "^0.2.3"))
        self.assertFalse(satisfies("0.3.0", "^0.2.3"))

    def test_tilde(self):
        self.assertTrue(satisfies("1.2.9", "~1.2.3"))
        self.assertFalse(satisfies("1.3.0", "~1.2.3"))

    def test_comparators(self):
        self.assertTrue(satisfies("1.5.0", ">=1.0.0 <2.0.0"))
        self.assertFalse(satisfies("2.0.0", ">=1.0.0 <2.0.0"))
        self.assertTrue(satisfies("1.2.3", ">1.0.0"))
        self.assertTrue(satisfies("1.2.3", "=1.2.3"))

    def test_x_ranges(self):
        self.assertTrue(satisfies("1.2.9", "1.2.x"))
        self.assertFalse(satisfies("1.3.0", "1.2.x"))
        self.assertTrue(satisfies("1.9.9", "1.x"))
        self.assertFalse(satisfies("2.0.0", "1.x"))

    def test_star(self):
        self.assertTrue(satisfies("9.9.9", "*"))

    def test_or(self):
        self.assertTrue(satisfies("2.5.0", "^1.0.0 || ^2.0.0"))
        self.assertFalse(satisfies("3.0.0", "^1.0.0 || ^2.0.0"))

    def test_max_satisfying(self):
        vs = ["1.0.0", "1.2.0", "1.5.0", "2.0.0"]
        self.assertEqual(str(max_satisfying(vs, "^1.0.0")), "1.5.0")
        self.assertIsNone(max_satisfying(vs, "^3.0.0"))


if __name__ == "__main__":
    unittest.main()
