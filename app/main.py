from fastapi import FastAPI

from .config import check_production_settings
from .db import Base, engine
from .routers import admin, auth, patients, reports

check_production_settings()
app = FastAPI(title="MedProfile", version="0.1.0")
Base.metadata.create_all(engine)

app.include_router(auth.router)
app.include_router(patients.router)
app.include_router(reports.router)
app.include_router(admin.router)


@app.get("/health")
def health():
    return {"status": "ok"}
