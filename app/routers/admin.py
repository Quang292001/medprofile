from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import AuditLog
from ..security import require_role

router = APIRouter(prefix="/admin", tags=["admin"])


class AuditOut(BaseModel):
    id: int
    user_id: int | None
    action: str
    resource: str
    resource_id: int | None


@router.get("/audit", response_model=list[AuditOut])
def audit_log(limit: int = 100, db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    rows = db.scalars(select(AuditLog).order_by(AuditLog.id.desc()).limit(min(limit, 500))).all()
    return [AuditOut(id=r.id, user_id=r.user_id, action=r.action, resource=r.resource, resource_id=r.resource_id) for r in rows]
