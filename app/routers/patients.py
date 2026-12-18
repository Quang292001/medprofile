from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Appointment, Measurement, Patient
from ..schemas import (AppointmentIn, AppointmentOut, MeasurementIn,
                       MeasurementOut, PatientIn, PatientOut)
from ..security import audit, require_role

router = APIRouter(tags=["patients"])
READ = ("admin", "clinician", "viewer")
WRITE = ("admin", "clinician")


def _patient_or_404(db: Session, pid: int) -> Patient:
    p = db.get(Patient, pid)
    if p is None:
        raise HTTPException(404, "Patient not found")
    return p


@router.post("/patients", response_model=PatientOut, status_code=201)
def create_patient(body: PatientIn, db: Session = Depends(get_db), user=Depends(require_role(*WRITE))):
    p = Patient(**body.model_dump())
    db.add(p)
    db.commit()
    audit(db, user, "create", "patient", p.id)
    return p


@router.get("/patients", response_model=list[PatientOut])
def list_patients(db: Session = Depends(get_db), user=Depends(require_role(*READ))):
    audit(db, user, "list", "patient")
    return db.scalars(select(Patient).order_by(Patient.id)).all()


@router.get("/patients/{pid}", response_model=PatientOut)
def get_patient(pid: int, db: Session = Depends(get_db), user=Depends(require_role(*READ))):
    p = _patient_or_404(db, pid)
    audit(db, user, "read", "patient", pid)
    return p


@router.post("/appointments", response_model=AppointmentOut, status_code=201)
def create_appointment(body: AppointmentIn, db: Session = Depends(get_db), user=Depends(require_role(*WRITE))):
    _patient_or_404(db, body.patient_id)
    a = Appointment(**body.model_dump())
    db.add(a)
    db.commit()
    audit(db, user, "create", "appointment", a.id)
    return a


@router.get("/patients/{pid}/appointments", response_model=list[AppointmentOut])
def list_appointments(pid: int, db: Session = Depends(get_db), user=Depends(require_role(*READ))):
    _patient_or_404(db, pid)
    audit(db, user, "list", "appointment", pid)
    return db.scalars(select(Appointment).where(Appointment.patient_id == pid).order_by(Appointment.start_at)).all()


@router.post("/patients/{pid}/measurements", response_model=MeasurementOut, status_code=201)
def add_measurement(pid: int, body: MeasurementIn, db: Session = Depends(get_db), user=Depends(require_role(*WRITE))):
    _patient_or_404(db, pid)
    m = Measurement(patient_id=pid, **body.model_dump())
    db.add(m)
    db.commit()
    audit(db, user, "create", "measurement", m.id)
    return m
