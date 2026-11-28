"""School (tashkilot) scoping for admins.

An admin with `school_id` is a school admin (direktor): every admin-facing
query and permission check is limited to that school's classes. An admin
without one is the founder and sees every school. Teachers are scoped by
their own class/subject assignments elsewhere and are not affected here.
"""
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.org import Class
from app.models.user import User, UserRole


def admin_school_id(user: User) -> int | None:
    """The school an admin is limited to, or None (founder / not an admin)."""
    if user.role == UserRole.admin:
        return user.school_id
    return None


def is_super_admin(user: User) -> bool:
    return user.role == UserRole.admin and user.school_id is None


def school_class_ids(school_id: int):
    """SELECT of a school's class ids — for `Exam.class_id.in_(...)` style filters."""
    return select(Class.id).where(Class.school_id == school_id)


def admin_can_see_class(db: Session, user: User, class_id: int | None) -> bool:
    """False only for a school admin looking at another school's class."""
    sid = admin_school_id(user)
    if sid is None:
        return True
    klass = db.get(Class, class_id) if class_id is not None else None
    return klass is not None and klass.school_id == sid


def ensure_admin_class(db: Session, user: User, class_id: int | None) -> None:
    """404 (not 403: another school's data should look absent) for a school
    admin touching a class outside their school; no-op for everyone else."""
    if not admin_can_see_class(db, user, class_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topilmadi")


def ensure_super_admin(user: User) -> None:
    if not is_super_admin(user):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Faqat bosh administrator")
