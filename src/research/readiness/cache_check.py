from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ObservationCacheReadinessResult:
    available_years: tuple[int, ...]
    missing_years: tuple[int, ...]
    missing_columns: tuple[str, ...]

    @property
    def passed(self) -> bool:
        return (
            not self.missing_years
            and not self.missing_columns
        )


class ObservationCacheReadinessCheck:
    def validate(
        self,
        *,
        repository,
        required_years: tuple[int, ...],
        required_columns: tuple[str, ...],
    ) -> ObservationCacheReadinessResult:
        cache_files = repository.cache_files()

        available_years = tuple(
            sorted(
                repository.extract_year(path)
                for path in cache_files
            )
        )

        missing_years = tuple(
            sorted(
                set(required_years)
                - set(available_years)
            )
        )

        missing_columns: set[str] = set()

        if not missing_years:
            for _, observations in repository.iter_years():
                missing_columns.update(
                    set(required_columns)
                    - set(observations.columns)
                )

        return ObservationCacheReadinessResult(
            available_years=available_years,
            missing_years=missing_years,
            missing_columns=tuple(
                sorted(missing_columns)
            ),
        )
