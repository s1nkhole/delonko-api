from app.database import SessionLocal
from app.demo_data import DEMO_PROJECTS
from app.models import Attachment, Event, Indicator, Participant, Project


def load_demo_data():
    db = SessionLocal()
    try:
        # чтобы при перезапуске контейнера данные не дублировались
        if db.query(Project).first() is not None:
            print("В базе уже есть проекты, демо-данные не загружаю")
            return

        for item in DEMO_PROJECTS:
            project = Project(**item["project"])
            db.add(project)
            db.flush()  # после flush у проекта появляется id

            event_ids = {}
            for ev in item["events"]:
                event = Event(
                    project_id=project.id,
                    title=ev["title"],
                    date=ev["date"],
                    location=ev["location"],
                    description=ev["description"],
                )
                for p in ev["participants"]:
                    event.participants.append(Participant(**p))
                for a in ev["attachments"]:
                    event.attachments.append(Attachment(**a))
                db.add(event)
                db.flush()
                event_ids[ev["key"]] = event.id

            for ind in item["indicators"]:
                fields = dict(ind)
                event_key = fields.pop("event")
                db.add(Indicator(project_id=project.id, event_id=event_ids[event_key], **fields))

            print(f"Загружен проект {project.id}: {project.name}")

        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    load_demo_data()
