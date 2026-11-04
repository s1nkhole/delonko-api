from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.calculations import (
    EventData,
    IndicatorData,
    ProjectData,
    ReportAlreadyApproved,
    ReportIncomplete,
    build_report,
    ensure_can_submit,
)
from app.config import settings
from app.constants import REPORT_STATUS_APPROVED, REPORT_STATUS_DRAFT
from app.database import get_db
from app.models import Event, Indicator, Report
from app.routers.projects import get_project_or_404
from app.schemas import ReportCreate, ReportOut

router = APIRouter(prefix="/api/v1/reports", tags=["reports"])


def get_report_or_404(db: Session, report_id: str) -> Report:
    report = db.get(Report, report_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Отчёт не найден")
    return report


@router.post("", response_model=ReportOut, status_code=201)
def create_report(data: ReportCreate, db: Session = Depends(get_db)):
    project = get_project_or_404(db, data.project_id)

    # мероприятия периода, границы включительно
    events = (
        db.query(Event)
        .filter(
            Event.project_id == project.id,
            Event.date >= data.period_start,
            Event.date <= data.period_end,
        )
        .all()
    )
    period_event_ids = {e.id for e in events}
    all_event_ids = {row[0] for row in db.query(Event.id).filter(Event.project_id == project.id)}

    # Показатель попадает в период через дату своего мероприятия.
    # Показатели без мероприятия даты не имеют, поэтому попадают в любой отчёт проекта
    # и снижают полноту, пока их не привяжут.
    all_indicators = db.query(Indicator).filter(Indicator.project_id == project.id).all()
    indicators = [
        i for i in all_indicators if i.event_id is None or i.event_id in period_event_ids
    ]

    result = build_report(
        ProjectData(
            name=project.name,
            fpg_grant_id=project.fpg_grant_id,
            start_date=project.start_date,
            end_date=project.end_date,
        ),
        [
            EventData(
                id=e.id,
                title=e.title,
                event_date=e.date,
                description=e.description,
                participants_count=len(e.participants),
                attachments_count=len(e.attachments),
            )
            for e in events
        ],
        [
            IndicatorData(
                id=i.id,
                name=i.name,
                indicator_type=i.indicator_type,
                value=i.value,
                target_value=i.target_value,
                unit=i.unit,
                event_id=i.event_id,
            )
            for i in indicators
        ],
        all_event_ids,
        settings.deviation_threshold_pct,
    )

    report = Report(
        project_id=project.id,
        period_start=data.period_start,
        period_end=data.period_end,
        status=REPORT_STATUS_DRAFT,
        summary=result["summary"],
        completeness_pct=result["completeness_pct"],
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


@router.get("/{report_id}", response_model=ReportOut)
def get_report(report_id: str, db: Session = Depends(get_db)):
    return get_report_or_404(db, report_id)


@router.post("/{report_id}/submit", response_model=ReportOut)
def submit_report(report_id: str, db: Session = Depends(get_db)):
    report = get_report_or_404(db, report_id)

    try:
        ensure_can_submit(report.status, report.completeness_pct, settings.min_completeness_to_submit)
    except ReportAlreadyApproved as e:
        raise HTTPException(status_code=409, detail=str(e))
    except ReportIncomplete as e:
        raise HTTPException(status_code=400, detail=str(e))

    report.status = REPORT_STATUS_APPROVED
    db.commit()
    db.refresh(report)
    return report
