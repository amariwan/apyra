"""Scan tracked files for committed secrets.

A small, dependency-free safety net for local release checks and CI. It only
looks at files tracked by git, skips binary content, and allowlists obvious
documentation and test placeholders.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("private key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("Slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("PyPI token", re.compile(r"\bpypi-AgEIcHlwaS5vcmc[A-Za-z0-9_-]{20,}\b")),
    (
        "generic credential assignment",
        re.compile(
            r"""(?ix)
            (?:api[_-]?key|secret|token|password|passwd|credential)
            \s*[:=]\s*
            ["'](?P<value>[A-Za-z0-9_\-./+=]{16,})["']
            """
        ),
    ),
)

# Values that are clearly fixtures rather than live credentials.
_PLACEHOLDER = re.compile(
    r"""(?ix)
    (
        test | example | dummy | fake | placeholder | changeme | sample |
        quickstart | validation | localhost | your[-_] | xxx |
        secret[-_]with | at[-_]least[-_]32[-_]bytes | apyra
    )
    """
)


def tracked_files(root: Path) -> Iterator[Path]:
    """Yield repository-relative paths tracked by git."""
    git = shutil.which("git")
    if git is None:
        raise RuntimeError("git is required to enumerate tracked files")
    result = subprocess.run(  # noqa: S603
        [git, "-C", str(root), "ls-files", "-z"],
        check=True,
        capture_output=True,
    )
    for raw in result.stdout.split(b"\0"):
        if raw:
            yield Path(raw.decode("utf-8"))


def scan_file(path: Path) -> list[tuple[int, str, str]]:
    """Return ``(line number, rule, line)`` findings for one file."""
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return []
    findings: list[tuple[int, str, str]] = []
    is_test = "tests" in path.parts
    for number, line in enumerate(text.splitlines(), start=1):
        for rule, pattern in _PATTERNS:
            match = pattern.search(line)
            if match is None:
                continue
            # Test fixtures legitimately contain credential-shaped strings;
            # high-confidence rules (tokens, private keys) still apply there.
            if is_test and rule == "generic credential assignment":
                continue
            value = match.groupdict().get("value", match.group(0))
            if _PLACEHOLDER.search(value):
                continue
            findings.append((number, rule, line.strip()))
    return findings


def scan(root: Path = ROOT) -> list[str]:
    """Return formatted findings for the whole repository."""
    problems: list[str] = []
    for relative in tracked_files(root):
        path = root / relative
        if not path.is_file():
            continue
        for number, rule, line in scan_file(path):
            problems.append(f"{relative}:{number}: possible {rule}: {line}")
    return problems


def main() -> int:
    problems = scan()
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    print("SECRET SCAN OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
