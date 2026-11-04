from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Project, ProjectHistory
from app.schemas import HistoryOut, ProjectCreate, ProjectCreated, ProjectOut, ProjectUpdate

router = APIRouter(prefix="/api/v1/projects", tags=["projects"])


def get_project_or_404(db: Session, project_id: str) -> Project:
    project = db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Проект не найден")
    return project


@router.post("", response_model=ProjectCreated, status_code=201)
def create_project(data: ProjectCreate, db: Session = Depends(get_db)):
    project = Project(**data.model_dump())
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(project_id: str, db: Session = Depends(get_db)):
    return get_project_or_404(db, project_id)


@router.put("/{project_id}", response_model=ProjectOut)
def update_project(project_id: str, data: ProjectUpdate, db: Session = Depends(get_db)):
    project = get_project_or_404(db, project_id)
    changes = data.model_dump(exclude_none=True)

    # даты проверяю уже с учётом того, что лежит в базе: могли прислать только одну из них
    start = changes.get("start_date", project.start_date)
    end = changes.get("end_date", project.end_date)
    if end < start:
        raise HTTPException(status_code=422, detail="end_date не может быть раньше start_date")

    for field, new_value in changes.items():
        old_value = getattr(project, field)
        if old_value == new_value:
            continue
        db.add(
            ProjectHistory(
                project_id=project.id,
                field=field,
                old_value=None if old_value is None else str(old_value),
                new_value=str(new_value),
            )
        )
        setattr(project, field, new_value)

    db.commit()
    db.refresh(project)
    return project


@router.get("/{project_id}/history", response_model=List[HistoryOut])
def get_project_history(project_id: str, db: Session = Depends(get_db)):
    get_project_or_404(db, project_id)
    return (
        db.query(ProjectHistory)
        .filter(ProjectHistory.project_id == project_id)
        .order_by(ProjectHistory.id)
        .all()
    )
