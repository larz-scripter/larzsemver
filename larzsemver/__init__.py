"""larzsemver - Semantic Versioning 2.0.0. Pure Python, zero dependencies.

    from larzsemver import Version, satisfies, max_satisfying
    Version.parse("1.2.3"); satisfies("1.5.0", "^1.2.0")

Part of the Larz stack - https://github.com/larz-scripter/larzsemver
"""

from .semver import (
    SemVerError,
    Version,
    max_satisfying,
    satisfies,
    sort_versions,
)

__version__ = "0.1.0"
__all__ = ["Version", "satisfies", "sort_versions", "max_satisfying",
           "SemVerError", "__version__"]
