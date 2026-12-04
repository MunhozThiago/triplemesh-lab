"""Small Windows compatibility surface for meshcore_sim's test imports.

The upstream simulator uses POSIX resource limits only for optional process
isolation. This shim deliberately does not emulate limits; it only lets the
pure Python model and configuration tests import on Windows. Native agent
tests remain unavailable until a POSIX/CMake environment builds the agents.
"""

RLIMIT_NOFILE = 7
RLIMIT_AS = 9


def getrlimit(_kind: int) -> tuple[int, int]:
    return (2**15, 2**15)


def setrlimit(_kind: int, _limits: tuple[int, int]) -> None:
    return None
