from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.calculations import check_indicator
from app.config import settings
from app.database import get_db
from app.models import Event, Indicator
from app.routers.projects import get_project_or_404
from app.schemas import IndicatorCreate, IndicatorOut

router = APIRouter(prefix="/api/v1/projects", tags=["indicators"])


@router.post("/{project_id}/indicators", response_model=IndicatorOut, status_code=201)
def create_indicator(project_id: str, data: IndicatorCreate, db: Session = Depends(get_db)):
    project = get_project_or_404(db, project_id)

    if data.event_id is not None:
        event = db.get(Event, data.event_id)
        if event is None or event.project_id != project.id:
            raise HTTPException(status_code=404, detail="Мероприятие не найдено в этом проекте")

    indicator = Indicator(
        project_id=project.id,
        event_id=data.event_id,
        name=data.name,
        indicator_type=data.indicator_type.value,
        value=data.value,
        target_value=data.target_value,
        unit=data.unit,
        period=data.period,
    )
    db.add(indicator)
    db.commit()
    db.refresh(indicator)

    deviation, warning = check_indicator(
        indicator.value, indicator.target_value, settings.deviation_threshold_pct
    )
    return IndicatorOut(
        id=indicator.id,
        name=indicator.name,
        indicator_type=indicator.indicator_type,
        value=indicator.value,
        target_value=indicator.target_value,
        unit=indicator.unit,
        period=indicator.period,
        deviation_pct=deviation,
        warning=warning,
    )
