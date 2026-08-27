from __future__ import annotations

import importlib
import inspect


MODULE = (
    "src.research.strategy."
    "generation3_corrective_v1_gross_property_conclusion"
)


def _module():
    return importlib.import_module(MODULE)


def test_conclusion_has_no_parameter_search_or_override_surface() -> None:
    m = _module()

    signature = inspect.signature(
        m.build_generation3_corrective_v1_gross_property_conclusion
    )

    assert tuple(signature.parameters) == ()


def test_conclusion_binds_exact_frozen_corrective_result_sha() -> None:
    m = _module()

    assert (
        m.GENERATION3_CORRECTIVE_V1_RESULT_SHA256
        == "b31f3880db7b498215880c5bc47eb68424b574ad7b1c8adfe2e88b9713cf4591"
    )


def test_conclusion_uses_family_level_holm_fwer() -> None:
    m = _module()

    payload = m.build_generation3_corrective_v1_gross_property_conclusion()

    assert payload["multiplicity"]["method"] == "HOLM_FWER"
    assert payload["multiplicity"]["alpha"] == 0.05
    assert payload["multiplicity"]["family_size"] == 5
    assert payload["multiplicity"]["rejections"] == 5


def test_all_five_hypotheses_are_retained_gross_properties() -> None:
    m = _module()

    payload = m.build_generation3_corrective_v1_gross_property_conclusion()

    results = payload["hypothesis_conclusions"]

    assert len(results) == 5

    expected = {
        "G3_DESIGN_02_V1",
        "G3_DESIGN_04_V1",
        "G3_DESIGN_07_V1",
        "G3_DESIGN_08_V1",
        "G3_DESIGN_10_V1",
    }

    assert {x["strategy_hypothesis_id"] for x in results} == expected

    assert all(
        x["scientific_disposition"] == "RETAINED_GROSS_PROPERTY"
        for x in results
    )

    assert all(x["holm_reject"] is True for x in results)
    assert all(x["bootstrap_95_lower_gt_zero"] is True for x in results)


def test_conclusion_preserves_gross_vs_economic_boundary() -> None:
    m = _module()

    payload = m.build_generation3_corrective_v1_gross_property_conclusion()

    assert payload["claim_boundary"] == (
        "HISTORICAL_GROSS_MATHEMATICAL_PROPERTY_ONLY"
    )

    assert payload["economic_feasibility_assessed"] is False
    assert payload["empirical_transaction_costs_assessed"] is False
    assert payload["optimization_performed"] is False


def test_conclusion_contains_observed_family_statistics() -> None:
    m = _module()

    payload = m.build_generation3_corrective_v1_gross_property_conclusion()

    by_id = {
        x["strategy_hypothesis_id"]: x
        for x in payload["hypothesis_conclusions"]
    }

    assert by_id["G3_DESIGN_07_V1"]["positive_years"] == 10
    assert by_id["G3_DESIGN_08_V1"]["positive_years"] == 10
    assert by_id["G3_DESIGN_10_V1"]["positive_years"] == 10

    assert by_id["G3_DESIGN_02_V1"]["positive_years"] == 9
    assert by_id["G3_DESIGN_04_V1"]["positive_years"] == 9

    assert by_id["G3_DESIGN_07_V1"]["holm_adjusted_p"] == 0.004883
    assert by_id["G3_DESIGN_08_V1"]["holm_adjusted_p"] == 0.004883
    assert by_id["G3_DESIGN_10_V1"]["holm_adjusted_p"] == 0.004883

    assert by_id["G3_DESIGN_02_V1"]["holm_adjusted_p"] == 0.013672
    assert by_id["G3_DESIGN_04_V1"]["holm_adjusted_p"] == 0.013672


def test_conclusion_is_deterministic() -> None:
    m = _module()

    first = m.build_generation3_corrective_v1_gross_property_conclusion()
    second = m.build_generation3_corrective_v1_gross_property_conclusion()

    assert first == second


def test_conclusion_materializer_exclusive_creates(tmp_path) -> None:
    import json

    m = _module()
    destination = tmp_path / "gross_property_conclusion.json"

    m.materialize_generation3_corrective_v1_gross_property_conclusion(
        destination=destination
    )

    assert destination.is_file()

    document = json.loads(destination.read_text())

    assert document == (
        m.build_generation3_corrective_v1_gross_property_conclusion()
    )


def test_conclusion_materializer_refuses_overwrite(tmp_path) -> None:
    import pytest

    m = _module()
    destination = tmp_path / "gross_property_conclusion.json"
    destination.write_text("{}\n")

    with pytest.raises(
        RuntimeError,
        match="already exists",
    ):
        m.materialize_generation3_corrective_v1_gross_property_conclusion(
            destination=destination
        )
