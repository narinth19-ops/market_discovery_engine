from src.research.candidate import Candidate, CandidateRanker, CandidateResult


def make_result(
    name: str,
    trades: int,
    win_rate: float,
    profit_factor: float,
    expectancy: float,
) -> CandidateResult:
    return CandidateResult(
        candidate=Candidate(name=name, filters={}),
        trades=trades,
        win_rate=win_rate,
        profit_factor=profit_factor,
        expectancy=expectancy,
    )


def test_rank_orders_by_profit_factor_first():
    results = [
        make_result("low_pf", 100, 0.6, 1.1, 0.05),
        make_result("high_pf", 50, 0.5, 1.5, 0.01),
    ]

    ranked = CandidateRanker().rank(results)

    assert [result.candidate.name for result in ranked] == [
        "high_pf",
        "low_pf",
    ]


def test_rank_uses_expectancy_as_tiebreaker():
    results = [
        make_result("low_expectancy", 100, 0.6, 1.2, 0.01),
        make_result("high_expectancy", 100, 0.5, 1.2, 0.08),
    ]

    ranked = CandidateRanker().rank(results)

    assert ranked[0].candidate.name == "high_expectancy"


def test_rank_uses_win_rate_as_second_tiebreaker():
    results = [
        make_result("low_win_rate", 100, 0.4, 1.2, 0.05),
        make_result("high_win_rate", 100, 0.6, 1.2, 0.05),
    ]

    ranked = CandidateRanker().rank(results)

    assert ranked[0].candidate.name == "high_win_rate"


def test_rank_uses_trades_as_final_tiebreaker():
    results = [
        make_result("few_trades", 50, 0.5, 1.2, 0.05),
        make_result("many_trades", 200, 0.5, 1.2, 0.05),
    ]

    ranked = CandidateRanker().rank(results)

    assert ranked[0].candidate.name == "many_trades"


def test_rank_filters_by_min_trades():
    results = [
        make_result("too_few", 9, 0.9, 2.0, 0.2),
        make_result("enough", 10, 0.5, 1.1, 0.01),
    ]

    ranked = CandidateRanker().rank(results, min_trades=10)

    assert [result.candidate.name for result in ranked] == ["enough"]


def test_rank_frame_calculates_robustness_score():
    import pandas as pd

    results = pd.DataFrame(
        {
            "candidate": ["a", "a", "b", "b"],
            "test_year": [2020, 2021, 2020, 2021],
            "profit_factor": [1.2, 1.3, 2.0, 0.5],
            "mean_r": [0.1, 0.2, 0.5, -0.2],
            "count": [100, 100, 10, 10],
        }
    )

    ranked = CandidateRanker().rank_frame(results)

    assert "robustness_score" in ranked.columns
    assert "consistency" in ranked.columns
    assert ranked.iloc[0]["candidate"] == "a"
