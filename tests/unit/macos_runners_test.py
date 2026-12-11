"""Owner 12-11: macOS jobs of the owner's repositories run on the owner's Tart VM runners, not on hosted macOS."""

import re
from pathlib import Path

import pytest

WORKFLOWS = sorted((Path(__file__).resolve().parents[2] / ".github" / "workflows").glob("*.y*ml"))
HOSTED_MACOS = re.compile(r"\bmacos-(latest|\d+)")
VM = 'fromJSON(\'["self-hosted","heinzel-mac-ci"]\')'


def offending(text: str) -> list[str]:
    """Every runs-on line of a workflow that names macOS without routing trusted events to the VM runners."""
    if not HOSTED_MACOS.search(re.sub(r"#.*", "", text)):
        return []
    return [
        line.strip()
        for line in text.splitlines()
        if line.strip().startswith("runs-on:") and ("macos" in line or "matrix.os" in line) and VM not in line
    ]


@pytest.mark.unit
def test_every_macos_job_runs_on_the_vm_runners() -> None:
    bad = {path.name: lines for path in WORKFLOWS if (lines := offending(path.read_text(encoding="utf-8")))}
    assert not bad, f"hosted macOS runner labels (route them to self-hosted + heinzel-mac-ci): {bad}"


@pytest.mark.unit
def test_the_check_catches_a_hosted_label() -> None:
    assert offending("jobs:\n  t:\n    runs-on: macos-latest\n")
    assert offending(
        "jobs:\n  t:\n    runs-on: ${{ matrix.os }}\n    strategy:\n      matrix:\n        os: [macos-latest]\n"
    )
    assert not offending("jobs:\n  t:\n    runs-on: ubuntu-latest\n")
