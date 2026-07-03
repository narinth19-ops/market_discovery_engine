from src.research.month_effect import MonthEffectResearch
from src.research.registry import create_research, list_research
from src.research.session_effect import SessionEffectResearch
from src.research.weekday_effect import WeekdayEffectResearch


def test_list_research():
    items = list_research()

    assert "session_effect" in items
    assert "weekday_effect" in items
    assert "month_effect" in items


def test_create_session_effect():
    research = create_research("session_effect")

    assert isinstance(research, SessionEffectResearch)


def test_create_weekday_effect():
    research = create_research("weekday_effect")

    assert isinstance(research, WeekdayEffectResearch)


def test_create_month_effect():
    research = create_research("month_effect")

    assert isinstance(research, MonthEffectResearch)


def test_create_unknown_research_fails():
    try:
        create_research("unknown")
    except ValueError as e:
        assert "Unknown research hypothesis" in str(e)
