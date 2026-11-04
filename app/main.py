from fastapi import FastAPI

from app.routers import events, indicators, projects, reports

app = FastAPI(title="ДелоНКО: учёт проектов и отчётность ФПГ", version="1.0.0")

app.include_router(projects.router)
app.include_router(events.router)
app.include_router(indicators.router)
app.include_router(reports.router)


@app.get("/health")
def health():
    return {"status": "ok"}
