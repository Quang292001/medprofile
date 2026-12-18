from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import llm
from ..db import get_db
from ..models import Measurement, Patient, Report
from ..reports import build_report, load_spec
from ..schemas import ReportOut
from ..security import audit, require_role

router = APIRouter(tags=["reports"])


@router.post("/patients/{pid}/reports", response_model=ReportOut, status_code=201)
def generate_report(pid: int, db: Session = Depends(get_db), user=Depends(require_role("admin", "clinician"))):
    patient = db.get(Patient, pid)
    if patient is None:
        raise HTTPException(404, "Patient not found")
    ms = db.scalars(select(Measurement).where(Measurement.patient_id == pid)).all()
    if not ms:
        raise HTTPException(422, "No measurements for this patient")
    content = build_report(patient, ms, load_spec(), date.today())
    rep = Report(patient_id=pid, created_by=user.id, content=content, summary=llm.summarize(content))
    db.add(rep)
    db.commit()
    audit(db, user, "create", "report", rep.id)
    return rep


@router.get("/patients/{pid}/reports", response_model=list[ReportOut])
def list_reports(pid: int, db: Session = Depends(get_db), user=Depends(require_role("admin", "clinician", "viewer"))):
    audit(db, user, "list", "report", pid)
    return db.scalars(select(Report).where(Report.patient_id == pid).order_by(Report.id.desc())).all()
