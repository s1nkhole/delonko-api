from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Attachment, Event, Participant
from app.routers.projects import get_project_or_404
from app.schemas import EventCreate, EventCreated

router = APIRouter(prefix="/api/v1/projects", tags=["events"])


@router.post("/{project_id}/events", response_model=EventCreated, status_code=201)
def create_event(project_id: str, data: EventCreate, db: Session = Depends(get_db)):
    project = get_project_or_404(db, project_id)

    event = Event(
        project_id=project.id,
        title=data.title,
        date=data.date,
        location=data.location,
        description=data.description,
    )
    for p in data.participants:
        event.participants.append(Participant(pseudonym=p.pseudonym, category=p.category))
    for a in data.attachments:
        event.attachments.append(
            Attachment(file_name=a.file_name, material_type=a.material_type, url=a.url)
        )

    db.add(event)
    db.commit()
    db.refresh(event)
    return {"id": event.id, "participant_count": len(event.participants)}
