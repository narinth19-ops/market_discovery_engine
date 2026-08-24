from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
LAUNCHER = REPOSITORY_ROOT / "scripts" / "run_phase3b.py"
RUN_MANIFEST_IDENTITY = (
    "sha256:f161be6f15c3f93c1f39d08482265e1abedc98a806f3beda048091e8f0d85be7"
)


def _clean_environment() -> dict[str, str]:
    return {
        "PATH": os.environ.get("PATH", ""),
        "PYTHONDONTWRITEBYTECODE": "1",
    }


def test_probe_supplies_explicit_import_authority_from_foreign_cwd(
    tmp_path: Path,
) -> None:
    completed = subprocess.run(
        [
            sys.executable,
            str(LAUNCHER),
            "--probe",
            "--repository-root",
            str(REPOSITORY_ROOT),
        ],
        cwd=tmp_path,
        env=_clean_environment(),
        check=True,
        capture_output=True,
        text=True,
    )

    result = json.loads(completed.stdout)

    assert result == {
        "analysis_executed": False,
        "import_authority": str(REPOSITORY_ROOT),
        "phase_3_run_manifest_identity": RUN_MANIFEST_IDENTITY,
        "probe": "PASS",
    }


def test_probe_is_deterministic_without_ambient_pythonpath(tmp_path: Path) -> None:
    command = [
        sys.executable,
        str(LAUNCHER),
        "--probe",
        "--repository-root",
        str(REPOSITORY_ROOT),
    ]

    first = subprocess.run(
        command,
        cwd=tmp_path,
        env=_clean_environment(),
        check=True,
        capture_output=True,
        text=True,
    )
    second = subprocess.run(
        command,
        cwd=tmp_path,
        env=_clean_environment(),
        check=True,
        capture_output=True,
        text=True,
    )

    assert first.stdout == second.stdout


def test_probe_rejects_incorrect_repository_root(tmp_path: Path) -> None:
    completed = subprocess.run(
        [
            sys.executable,
            str(LAUNCHER),
            "--probe",
            "--repository-root",
            str(tmp_path),
        ],
        cwd=tmp_path,
        env=_clean_environment(),
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode != 0
    assert "invalid Phase 3 repository root" in completed.stderr


def test_execute_rejects_unwritable_result_carrier_before_child_execution(
    tmp_path,
    monkeypatch,
) -> None:
    import subprocess

    from scripts import run_phase3b

    root = REPOSITORY_ROOT
    carrier = tmp_path / "phase3b_runner.py"
    carrier.write_text("raise AssertionError('must not execute')\n")

    calls = []

    def recording_run(*args, **kwargs):
        calls.append((args, kwargs))
        raise AssertionError("child process must not start")

    monkeypatch.setattr(subprocess, "run", recording_run)

    def reject_write_authority(path):
        raise PermissionError("result carrier is not writable")

    monkeypatch.setattr(
        run_phase3b,
        "_verify_result_carrier_write_authority",
        reject_write_authority,
        raising=False,
    )

    try:
        run_phase3b._execute(root, carrier)
    except PermissionError as exc:
        assert "result carrier is not writable" in str(exc)
    else:
        raise AssertionError("unwritable result carrier must fail closed")

    assert calls == []
