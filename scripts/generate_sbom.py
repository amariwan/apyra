"""Generate a CycloneDX SBOM for the Apyra release.

Exports the locked workspace dependency set with ``uv`` and converts it to a
CycloneDX document with ``cyclonedx-py``. The output name includes the release
version so artifacts stay traceable.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

from workspace_packages import discover_distributions

ROOT = Path(__file__).resolve().parents[1]


def run(command: list[str]) -> None:
    executable = shutil.which(command[0])
    if executable is None:
        raise RuntimeError(f"{command[0]} is required to generate the SBOM")
    subprocess.run([executable, *command[1:]], cwd=ROOT, check=True)  # noqa: S603


def generate(output: Path) -> Path:
    """Write the SBOM to ``output`` and return its path."""
    version = discover_distributions()[0].version
    if output.is_dir() or output.suffix == "":
        output = output / f"apyra-{version}-sbom.cdx.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="apyra-sbom-") as temp_dir:
        requirements = Path(temp_dir) / "requirements.txt"
        run(
            [
                "uv",
                "export",
                "--format",
                "requirements-txt",
                "--all-packages",
                "--all-extras",
                "--no-hashes",
                "--output-file",
                str(requirements),
            ]
        )
        run(
            [
                "uv",
                "run",
                "--no-project",
                "--with",
                "cyclonedx-bom",
                "cyclonedx-py",
                "requirements",
                str(requirements),
                "--output-file",
                str(output),
            ]
        )
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    output = generate(args.output.resolve())
    print(f"wrote {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
