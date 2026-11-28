"""Creates an admin user from the command line.

Without --school: a founder (bosh administrator) who sees every school —
needed once on a fresh database, since every other account-creation path in
this app (admin_management.py) requires an already-authenticated admin.

With --school: that school's director (maktab admini) — sees and manages only
that school's classes, students, teachers, exams and results
(app/core/scope.py). An existing admin can be moved to a school the same way.

Usage:
    python -m scripts.create_admin <username> <password> "<Full Name>" [--school "<School name>"]
    python -m scripts.create_admin <username> --set-school "<School name>"   # existing admin -> director
"""

import sys

from app.core.security import hash_password
from app.db.base import SessionLocal
from app.models.org import School
from app.models.user import User, UserRole

USAGE = ('Usage: python -m scripts.create_admin <username> <password> "<Full Name>" [--school "<School name>"]\n'
         '       python -m scripts.create_admin <username> --set-school "<School name>"')


def _school(db, name: str) -> School:
    school = db.query(School).filter(School.name == name).first()
    if school is None:
        names = ", ".join(s.name for s in db.query(School).order_by(School.id))
        print(f"School '{name}' not found. Existing: {names}")
        sys.exit(1)
    return school


def main() -> None:
    args = sys.argv[1:]
    db = SessionLocal()
    try:
        if len(args) == 3 and args[1] == "--set-school":
            user = db.query(User).filter_by(username=args[0], role=UserRole.admin).first()
            if user is None:
                print(f"Admin '{args[0]}' not found.")
                sys.exit(1)
            user.school_id = _school(db, args[2]).id
            db.commit()
            print(f"Admin '{user.username}' is now the director of '{args[2]}'.")
            return
        school = None
        if len(args) == 5 and args[3] == "--school":
            school = _school(db, args[4])
            args = args[:3]
        if len(args) != 3:
            print(USAGE)
            sys.exit(1)
        username, password, full_name = args
        if db.query(User).filter_by(username=username).first():
            print(f"User '{username}' already exists.")
            sys.exit(1)
        user = User(
            username=username,
            password_hash=hash_password(password),
            role=UserRole.admin,
            full_name=full_name,
            school_id=school.id if school else None,
        )
        db.add(user)
        db.commit()
        kind = f"director of '{school.name}'" if school else "founder (all schools)"
        print(f"Admin '{username}' created (id={user.id}) — {kind}.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
