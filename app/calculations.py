"""Все расчёты по отчётам. Здесь нет ни базы, ни FastAPI, только обычные функции,
поэтому их можно проверять тестами без HTTP."""

from dataclasses import dataclass
from datetime import date
from typing import List, Optional, Set, Tuple

from app.constants import (
    DEFAULT_DEVIATION_THRESHOLD_PCT,
    DEFAULT_MIN_COMPLETENESS,
    REPORT_STATUS_APPROVED,
)


@dataclass
class ProjectData:
    name: Optional[str]
    fpg_grant_id: Optional[str]
    start_date: Optional[date]
    end_date: Optional[date]


@dataclass
class EventData:
    id: str
    title: Optional[str]
    event_date: Optional[date]
    description: Optional[str]
    participants_count: int
    attachments_count: int


@dataclass
class IndicatorData:
    id: str
    name: Optional[str]
    indicator_type: Optional[str]
    value: Optional[float]
    target_value: Optional[float]
    unit: Optional[str]
    event_id: Optional[str]


class ReportAlreadyApproved(Exception):
    pass


class ReportIncomplete(Exception):
    pass


def is_filled(value) -> bool:
    # 0 и 0.0 считаются заполненными, пустой считается только None и пустая строка
    if value is None:
        return False
    if isinstance(value, str):
        return value.strip() != ""
    return True


def _raw_deviation(value: float, target: Optional[float]) -> Optional[float]:
    if target is None or target == 0:
        return None
    # округляю до 6 знаков, чтобы 1.3 против 1.0 не давало 30.000000000000004
    return round(100 * (value - target) / target, 6)


def calc_deviation_pct(value: float, target: Optional[float]) -> Optional[float]:
    raw = _raw_deviation(value, target)
    if raw is None:
        return None
    return round(raw, 2)


def check_indicator(
    value: float,
    target: Optional[float],
    threshold: float = DEFAULT_DEVIATION_THRESHOLD_PCT,
) -> Tuple[Optional[float], Optional[str]]:
    """Возвращает (deviation_pct, warning)."""
    raw = _raw_deviation(value, target)
    if raw is None:
        return None, "Целевое значение не задано или равно нулю"

    if abs(raw) > threshold:
        direction = "выше" if raw > 0 else "ниже"
        warning = f"Фактическое значение {direction} целевого более чем на {threshold:g}%"
        return round(raw, 2), warning

    return round(raw, 2), None


def calc_percent(filled: int, total: int) -> int:
    """Процент с округлением вверх от .5. Встроенный round() округляет 87.5 и 86.5
    в разные стороны, поэтому считаю на целых числах."""
    if total == 0:
        return 0
    return (200 * filled + total) // (2 * total)


def calc_completeness(
    project: ProjectData,
    events: List[EventData],
    indicators: List[IndicatorData],
    project_event_ids: Set[str],
) -> Tuple[int, List[str]]:
    """Возвращает (completeness_pct, список того, что не заполнено).

    project_event_ids это id всех мероприятий проекта, нужны для проверки event_id.
    """
    if not events or not indicators:
        problems = []
        if not events:
            problems.append("В выбранном периоде нет мероприятий")
        if not indicators:
            problems.append("В выбранном периоде нет показателей")
        return 0, problems

    checks: List[Tuple[bool, str]] = []

    project_fields = [
        ("name", "название"),
        ("fpg_grant_id", "номер гранта ФПГ"),
        ("start_date", "дата начала"),
        ("end_date", "дата окончания"),
    ]
    for field, label in project_fields:
        checks.append((is_filled(getattr(project, field)), f"Проект: не заполнено поле «{label}»"))

    for event in events:
        if is_filled(event.title):
            who = f"Мероприятие «{event.title}»"
        else:
            who = f"Мероприятие {event.id}"
        checks.append((is_filled(event.title), f"{who}: нет названия"))
        checks.append((is_filled(event.event_date), f"{who}: нет даты"))
        checks.append((is_filled(event.description), f"{who}: не заполнено описание"))
        checks.append((event.participants_count > 0, f"{who}: нет ни одного участника"))
        checks.append((event.attachments_count > 0, f"{who}: нет подтверждающих материалов"))

    for ind in indicators:
        if is_filled(ind.name):
            who = f"Показатель «{ind.name}»"
        else:
            who = f"Показатель {ind.id}"
        checks.append((is_filled(ind.name), f"{who}: нет названия"))
        checks.append((is_filled(ind.indicator_type), f"{who}: не указан тип"))
        checks.append((is_filled(ind.value), f"{who}: нет значения"))
        checks.append((is_filled(ind.unit), f"{who}: не указана единица измерения"))
        event_ok = ind.event_id is not None and ind.event_id in project_event_ids
        checks.append((event_ok, f"{who}: не привязан к мероприятию проекта"))

    filled = sum(1 for ok, _ in checks if ok)
    problems = [message for ok, message in checks if not ok]
    return calc_percent(filled, len(checks)), problems


def build_report(
    project: ProjectData,
    events: List[EventData],
    indicators: List[IndicatorData],
    project_event_ids: Set[str],
    threshold: float = DEFAULT_DEVIATION_THRESHOLD_PCT,
) -> dict:
    """Собирает summary и completeness_pct для отчёта."""
    warnings = []
    with_target = 0

    for ind in indicators:
        if ind.value is None:
            continue
        if ind.target_value is not None and ind.target_value != 0:
            with_target += 1
        _, warning = check_indicator(ind.value, ind.target_value, threshold)
        if warning:
            warnings.append(f"Показатель «{ind.name}»: {warning}")

    completeness, problems = calc_completeness(project, events, indicators, project_event_ids)

    return {
        "summary": {
            "indicators_total": len(indicators),
            "indicators_with_target": with_target,
            "warnings": warnings + problems,
        },
        "completeness_pct": completeness,
    }


def ensure_can_submit(
    status: str,
    completeness_pct: int,
    min_completeness: int = DEFAULT_MIN_COMPLETENESS,
) -> None:
    if status == REPORT_STATUS_APPROVED:
        raise ReportAlreadyApproved("Отчёт уже утверждён")
    if completeness_pct < min_completeness:
        raise ReportIncomplete(
            f"Полнота отчёта {completeness_pct}%, для утверждения нужно минимум {min_completeness}%"
        )
