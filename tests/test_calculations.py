import pytest

from app.calculations import (
    EventData,
    IndicatorData,
    ProjectData,
    ReportAlreadyApproved,
    ReportIncomplete,
    build_report,
    calc_completeness,
    calc_deviation_pct,
    calc_percent,
    check_indicator,
    ensure_can_submit,
)


def make_project():
    return ProjectData(
        name="Обучение волонтёров",
        fpg_grant_id="ФПГ-2025-100101",
        start_date="2025-01-01",
        end_date="2025-12-31",
    )


def make_event(**kwargs):
    data = dict(
        id="evt_1",
        title="Семинар",
        event_date="2025-03-05",
        description="Описание",
        participants_count=2,
        attachments_count=1,
    )
    data.update(kwargs)
    return EventData(**data)


def make_indicator(**kwargs):
    data = dict(
        id="ind_1",
        name="Обучено",
        indicator_type="количественный",
        value=10.0,
        target_value=10.0,
        unit="чел",
        event_id="evt_1",
    )
    data.update(kwargs)
    return IndicatorData(**data)


# --- отклонение ---

def test_deviation_below_target():
    assert calc_deviation_pct(5.0, 10.0) == -50.0


def test_deviation_above_target():
    assert calc_deviation_pct(15.0, 10.0) == 50.0


@pytest.mark.parametrize("target", [None, 0, 0.0])
def test_deviation_without_target_is_none(target):
    assert calc_deviation_pct(5.0, target) is None


def test_warning_when_deviation_over_30():
    deviation, warning = check_indicator(5.0, 10.0)
    assert deviation == -50.0
    assert warning == "Фактическое значение ниже целевого более чем на 30%"


def test_warning_for_value_above_target():
    _, warning = check_indicator(14.0, 10.0)
    assert "выше целевого" in warning


def test_no_warning_exactly_on_threshold():
    # ровно 30% это ещё не "больше 30%"
    assert check_indicator(7.0, 10.0) == (-30.0, None)
    assert check_indicator(1.3, 1.0) == (30.0, None)


def test_warning_when_target_is_zero():
    deviation, warning = check_indicator(5.0, 0)
    assert deviation is None
    assert "не задано или равно нулю" in warning


def test_threshold_can_be_changed():
    _, warning = check_indicator(8.0, 10.0, threshold=10)
    assert warning is not None


# --- полнота ---

def test_percent_rounding_half_up():
    assert calc_percent(7, 8) == 88
    assert calc_percent(1, 3) == 33
    assert calc_percent(2, 3) == 67
    assert calc_percent(0, 0) == 0


def test_completeness_full():
    pct, problems = calc_completeness(make_project(), [make_event()], [make_indicator()], {"evt_1"})
    assert pct == 100
    assert problems == []


def test_completeness_with_missing_fields():
    # у мероприятия нет описания и вложений: 2 проверки из 14 не пройдены
    event = make_event(description="", attachments_count=0)
    pct, problems = calc_completeness(make_project(), [event], [make_indicator()], {"evt_1"})
    assert pct == 86
    assert len(problems) == 2


def test_completeness_zero_without_events():
    pct, problems = calc_completeness(make_project(), [], [make_indicator()], {"evt_1"})
    assert pct == 0
    assert problems


def test_completeness_zero_without_indicators():
    pct, _ = calc_completeness(make_project(), [make_event()], [], {"evt_1"})
    assert pct == 0


def test_completeness_indicator_with_foreign_event():
    indicator = make_indicator(event_id="evt_other")
    pct, problems = calc_completeness(make_project(), [make_event()], [indicator], {"evt_1"})
    assert pct == 93
    assert "не привязан" in problems[0]


def test_missing_target_does_not_reduce_completeness():
    indicator = make_indicator(target_value=None)
    result = build_report(make_project(), [make_event()], [indicator], {"evt_1"})
    assert result["completeness_pct"] == 100
    assert result["summary"]["indicators_total"] == 1
    assert result["summary"]["indicators_with_target"] == 0
    assert len(result["summary"]["warnings"]) == 1


def test_report_summary_counts():
    indicators = [
        make_indicator(id="ind_1", value=5.0, target_value=10.0),
        make_indicator(id="ind_2", value=10.0, target_value=10.0),
        make_indicator(id="ind_3", value=3.0, target_value=None),
    ]
    result = build_report(make_project(), [make_event()], indicators, {"evt_1"})
    assert result["summary"]["indicators_total"] == 3
    assert result["summary"]["indicators_with_target"] == 2
    assert len(result["summary"]["warnings"]) == 2


# --- утверждение отчёта ---

def test_submit_allowed_from_90():
    ensure_can_submit("черновик", 90)
    ensure_can_submit("черновик", 100)


def test_submit_refused_when_incomplete():
    with pytest.raises(ReportIncomplete):
        ensure_can_submit("черновик", 89)


def test_submit_twice_refused():
    with pytest.raises(ReportAlreadyApproved):
        ensure_can_submit("утверждён", 100)


def test_already_approved_checked_before_completeness():
    with pytest.raises(ReportAlreadyApproved):
        ensure_can_submit("утверждён", 10)
