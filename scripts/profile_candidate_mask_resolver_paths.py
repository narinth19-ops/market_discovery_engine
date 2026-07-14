from __future__ import annotations

from collections.abc import Mapping


PROFILE_LABELS = (
    ("prefix_resolution", "Prefix resolution"),
    ("atomic_index_lookup", "Atomic index lookup"),
    ("direct_comparison", "Direct comparison"),
    ("mask_combination", "Mask combination"),
    ("candidate_evaluation", "Candidate evaluation"),
)


def format_profile_report(
    *,
    rows: int,
    candidates: int,
    repeats: int,
    timings: Mapping[str, float],
) -> str:
    total = sum(
        float(timings.get(key, 0.0))
        for key, _ in PROFILE_LABELS
    )

    lines = [
        f"Rows: {rows:,}",
        f"Candidates: {candidates:,}",
        f"Repeats: {repeats:,}",
        "",
    ]

    for key, label in PROFILE_LABELS:
        elapsed = float(timings.get(key, 0.0))
        percentage = (
            elapsed / total * 100.0
            if total > 0.0
            else 0.0
        )

        lines.append(
            f"{label}: {elapsed:.6f} sec ({percentage:.2f}%)"
        )

    lines.append(f"Total: {total:.6f} sec")

    return "\n".join(lines)
