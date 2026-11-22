"""MOCK (test) data for a demo/staging server: 4 organizations (schools), one class each, students with logins,
a teacher, an admin and a series of graded nazorat exams with improving / declining trends.
NEVER run on production data. Usage:  python -m scripts.seed_mock_exam [password]
Idempotent guard: refuses to run twice (looks for the 'exam.admin' user)."""

import random
import sys
from datetime import date, datetime, time, timedelta, timezone

from app.core.security import hash_password
from app.db.base import SessionLocal
from app.models.attempt import AttemptStatus, ExamAttempt
from app.models.exam import Exam, ExamStatus, Question, QuestionOption, QuestionType
from app.models.org import AcademicYear, Class, School
from app.models.user import Student, Subject, Teacher, TeacherClassSubject, User, UserRole
from app.services import ranking_service

YEAR = 2026
DATES = [date(2026, 9, 21), date(2026, 10, 5), date(2026, 10, 19), date(2026, 11, 2), date(2026, 11, 16)]
# school, grade_level, label, display_name, subjects, main kid, (start %, end %), classmates
PLAN = [
    ("Tibbiyot maktabi", 9, "Med", "9-Med", ["Biologiya", "Kimyo", "Matematika"], "Karimova Madina", (58, 88), ["Yusupova Zarina", "Nazarov Sardor", "Hamidova Laylo", "Saidov Jasur", "Normatova Malika"]),
    ("Asosiy maktab", 7, "A", "7-A", ["Matematika", "Ona tili", "Ingliz tili"], "Karimov Aziz", (84, 70), ["Rahimov Timur", "Aliyeva Sevara", "Ergashev Bobur", "Tursunova Dilnoza", "Qodirov Anvar"]),
    ("O'quv markaz", 10, "ENG", "Ingliz tili A2", ["Ingliz tili", "Matematika"], "Karimova Dilnoza", (62, 79), ["Mirzayeva Nigora", "Sobirov Otabek", "Ismoilova Kamola", "Abdullayev Farhod", "Xolmatova Feruza"]),
    ("Bog'cha", 0, "Q", "Quyoshcha (maktabga tayyorlov)", ["Savod", "Hisob"], "Karimov Bobur", (90, 94), ["Aliyev Doniyor", "Rahimova Sabina", "Tursunov Behruz", "Yusupova Munisa", "Nazarova Nodira"]),
]


def username_of(full: str) -> str:
    last, first = full.lower().split()
    return f"{last}.{first}"


def main() -> None:
    password = sys.argv[1] if len(sys.argv) > 1 else "exam1234"
    db = SessionLocal()
    try:
        if db.query(User).filter_by(username="exam.admin").first():
            print("Already seeded (exam.admin exists).")
            return
        rng = random.Random(2026)
        pw = hash_password(password)
        admin = User(username="exam.admin", password_hash=pw, role=UserRole.admin, full_name="Exam Administrator")
        tuser = User(username="exam.ustoz", password_hash=pw, role=UserRole.teacher, full_name="Yoqubov Sanjar")
        db.add_all([admin, tuser])
        db.flush()
        teacher = Teacher(user_id=tuser.id)
        db.add(teacher)
        db.flush()
        out = []
        for school_name, grade, label, display, subjects, main_kid, (p0, p1), mates in PLAN:
            school = School(name=school_name)
            db.add(school)
            db.flush()
            year = AcademicYear(school_id=school.id, label="2026-2027", start_date=date(2026, 9, 1), end_date=date(2027, 6, 30), is_current=True)
            db.add(year)
            db.flush()
            klass = Class(school_id=school.id, academic_year_id=year.id, grade_level=grade, label=label, display_name=display)
            db.add(klass)
            db.flush()
            subj = []
            for name in subjects:
                s = db.query(Subject).filter_by(name=name).first() or Subject(name=name)
                db.add(s)
                db.flush()
                subj.append(s)
                db.add(TeacherClassSubject(teacher_id=teacher.id, class_id=klass.id, subject_id=s.id))
            students = []
            for i, full in enumerate([main_kid] + mates):
                u = User(username=username_of(full), password_hash=pw, role=UserRole.student, full_name=full)
                db.add(u)
                db.flush()
                st = Student(user_id=u.id, class_id=klass.id, student_code=f"MOCK-{label}-{i + 1:02d}")
                db.add(st)
                db.flush()
                students.append(st)
            out.append((school_name, display, main_kid, students[0].id))
            for n, d in enumerate(DATES):
                subject = subj[n % len(subj)]
                start = datetime.combine(d, time(9, 0), tzinfo=timezone.utc) - timedelta(hours=5)
                exam = Exam(title=f"{subject.name} — nazorat {n + 1}", subject_id=subject.id, class_id=klass.id, created_by_id=tuser.id,
                            status=ExamStatus.closed, start_at=start, end_at=start + timedelta(hours=2), duration_minutes=30,
                            total_points=10, published_at=start - timedelta(days=1))
                db.add(exam)
                db.flush()
                for q in range(5):
                    ques = Question(exam_id=exam.id, order_index=q, question_type=QuestionType.mcq, prompt_text=f"Savol {q + 1}", points=2, needs_review=False)
                    db.add(ques)
                    db.flush()
                    for o in range(4):
                        db.add(QuestionOption(question_id=ques.id, order_index=o, option_text=f"Variant {o + 1}", is_correct=(o == 0)))
                for si, st in enumerate(students):
                    if si == 0:   # the main kid follows the planned trend
                        pct = p0 + (p1 - p0) * n / (len(DATES) - 1) + rng.uniform(-3, 3)
                    else:
                        pct = rng.uniform(55, 92)
                    if si == 3 and n == 2:
                        continue  # one classmate missed an exam
                    score = float(min(10, max(0, round(pct / 10))))
                    sub = start + timedelta(minutes=rng.randint(40, 100))
                    db.add(ExamAttempt(exam_id=exam.id, student_id=st.id, status=AttemptStatus.submitted, started_at=sub - timedelta(minutes=25),
                                       deadline_at=sub + timedelta(minutes=5), submitted_at=sub, score=score, max_score=10))
                db.commit()
                for st in students:
                    ranking_service.recompute_for_student(db, exam.id, st.id)
        db.commit()
        print("OK. Password for every exam account:", password)
        for school_name, display, kid, sid in out:
            print(f"  {school_name:18} {display:30} {kid:18} login: {username_of(kid)}  (exam student id {sid})")
        print("  Admin: exam.admin   Teacher: exam.ustoz")
    finally:
        db.close()


if __name__ == "__main__":
    main()
