"""Server-to-server read API for the ERP (parent portfolio).

Authenticated by a shared secret in the `X-Integration-Key` header
(settings.erp_api_key). Unset key = the whole router answers 404, so it is off
by default. Read-only: lists students (for ERP-side matching by class + name)
and returns one student's dynamics WITHOUT class rank (parents never see rank).
"""

import hmac

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.config import settings
from app.db.base import get_db
from app.models.org import School
from app.models.user import Student
from app.schemas.dynamics import DynamicsOut
from app.services import dynamics_service

router = APIRouter(prefix="/api/v1/integration", tags=["integration"])


def require_erp_key(x_integration_key: str | None = Header(default=None)) -> None:
    expected = settings.erp_api_key
    if not expected:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    if not x_integration_key or not hmac.compare_digest(x_integration_key, expected):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid integration key")


@router.get("/students", dependencies=[Depends(require_erp_key)])
def list_students(db: Session = Depends(get_db)):
    schools = dict(db.query(School.id, School.name).all())
    rows = db.query(Student).options(joinedload(Student.user), joinedload(Student.klass)).all()
    return [
        {
            "id": s.id,
            "full_name": s.user.full_name,
            "username": s.user.username,
            "class_name": s.klass.display_name,
            "school_id": s.klass.school_id,
            "school_name": schools.get(s.klass.school_id),
            "is_active": s.user.is_active,
        }
        for s in rows
    ]


@router.get("/students/{student_id}/dynamics", response_model=DynamicsOut, dependencies=[Depends(require_erp_key)])
def student_dynamics(student_id: int, school_year: int | None = None, db: Session = Depends(get_db)):
    student = db.get(Student, student_id)
    if student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="O'quvchi topilmadi")
    return dynamics_service.build_dynamics(db, student, school_year, include_rank=False)
