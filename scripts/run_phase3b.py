"""Explicit import authority for Phase 3B execution and result-free probes."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys


PHASE_3_RUN_MANIFEST_IDENTITY = (
    "sha256:f161be6f15c3f93c1f39d08482265e1abedc98a806f3beda048091e8f0d85be7"
)


def _repository_root(value: str) -> Path:
    root = Path(value).resolve()
    required = (
        root / "src/research/strategy/phase3_robustness_evaluator.py",
        root / "src/research/strategy/phase2b_preexecution_manifest.py",
        root / "docs/strategy-research/phase-3a/phase-3a-contract-manifest.json",
    )
    if not all(path.is_file() for path in required):
        raise argparse.ArgumentTypeError("invalid Phase 3 repository root")
    return root


def _import_environment(root: Path) -> dict[str, str]:
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(root)
    return environment


def _probe(root: Path) -> None:
    contract = root / "docs/strategy-research/phase-3a/phase-3a-contract-manifest.json"
    probe = """
import json
from pathlib import Path
import src.research.strategy.phase2b_preexecution_manifest
import src.research.strategy.phase3_robustness_evaluator

contract = json.loads(Path(__import__('sys').argv[1]).read_text())
expected = __import__('sys').argv[2]
if contract['identities']['phase_3_run_manifest_identity'] != expected:
    raise SystemExit('Phase 3 run manifest identity mismatch')
"""
    subprocess.run(
        [sys.executable, "-c", probe, str(contract), PHASE_3_RUN_MANIFEST_IDENTITY],
        cwd=root,
        env=_import_environment(root),
        check=True,
    )
    print(
        json.dumps(
            {
                "analysis_executed": False,
                "import_authority": str(root),
                "phase_3_run_manifest_identity": PHASE_3_RUN_MANIFEST_IDENTITY,
                "probe": "PASS",
            },
            sort_keys=True,
        )
    )


def _verify_result_carrier_write_authority(runner: Path) -> None:
    carrier_dir = runner.resolve().parent
    probe = carrier_dir / ".phase3b-write-authority-probe"

    try:
        with probe.open("xb") as output:
            output.write(b"phase3b-write-authority-probe\n")
        probe.unlink()
    except OSError as exc:
        try:
            probe.unlink(missing_ok=True)
        except OSError:
            pass
        raise PermissionError(
            f"Phase 3 result carrier is not writable: {carrier_dir}"
        ) from exc


def _execute(root: Path, runner: Path | None) -> None:
    if runner is None or not runner.resolve().is_file():
        raise SystemExit("--runner must identify the frozen Phase 3 runner")

    _verify_result_carrier_write_authority(runner)

    subprocess.run(
        [sys.executable, str(runner.resolve())],
        cwd=root,
        env=_import_environment(root),
        check=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--probe", action="store_true")
    mode.add_argument("--execute", action="store_true")
    parser.add_argument("--repository-root", required=True, type=_repository_root)
    parser.add_argument("--runner", type=Path)
    arguments = parser.parse_args()

    if arguments.probe:
        _probe(arguments.repository_root)
        return
    _execute(arguments.repository_root, arguments.runner)


if __name__ == "__main__":
    main()
