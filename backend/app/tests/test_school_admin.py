"""Maktab admini (direktor): an admin with `school_id` sees and manages only
their own school; the founder (admin without a school) sees everything; and
grade / school-wide rankings never mix two schools' students.

Every school's data must look absent (404) to another school's director,
not merely forbidden — the director shouldn't even learn it exists.
"""

from app.models.org import Class
from app.models.user import TeacherClassSubject, UserRole
from app.tests.factories import make_admin, make_class, make_exam, make_student, make_subject, make_teacher, make_user
from app.tests.test_overall_ranking import _make_scored_exam, _take_and_score


def _login(client, username, password="secret123"):
    resp = client.post("/api/v1/auth/login", json={"username": username, "password": password})
    assert resp.status_code == 200, resp.text
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def _setup(db):
    a = make_class(db, label="A", grade_level=8)          # school A (e.g. Tibbiyot)
    b = make_class(db, label="B", grade_level=8)          # school B (e.g. Asosiy maktab), same grade
    subject = make_subject(db)
    director_a = make_user(db, UserRole.admin, username="dir_a")
    director_a.school_id = a.school_id
    founder = make_admin(db, username="founder")
    db.commit()
    return a, b, subject, director_a, founder


def test_me_shows_school(client, db_session):
    a, _b, _s, _d, _f = _setup(db_session)
    me = client.get("/api/v1/auth/me", headers=_login(client, "dir_a")).json()
    assert me["school_id"] == a.school_id and me["school_name"]
    assert client.get("/api/v1/auth/me", headers=_login(client, "founder")).json()["school_id"] is None


def test_director_lists_only_own_school(client, db_session):
    a, b, subject, _d, _f = _setup(db_session)
    sa, sb = make_student(db_session, a), make_student(db_session, b)
    ea, eb = make_exam(db_session, a, subject), make_exam(db_session, b, subject)
    ta, tb = make_teacher(db_session), make_teacher(db_session)
    db_session.add_all([TeacherClassSubject(teacher_id=ta.id, class_id=a.id, subject_id=subject.id),
                        TeacherClassSubject(teacher_id=tb.id, class_id=b.id, subject_id=subject.id)])
    db_session.commit()
    h = _login(client, "dir_a")
    assert [s["id"] for s in client.get("/api/v1/admin/schools", headers=h).json()] == [a.school_id]
    assert [c["id"] for c in client.get("/api/v1/admin/classes", headers=h).json()] == [a.id]
    assert [s["id"] for s in client.get("/api/v1/admin/students", headers=h).json()] == [sa.id]
    assert [t["id"] for t in client.get("/api/v1/admin/teachers", headers=h).json()] == [ta.id]
    assert [e["id"] for e in client.get("/api/v1/admin/exams", headers=h).json()] == [ea.id]
    dash = client.get("/api/v1/admin/dashboard", headers=h).json()
    assert dash["counts"]["students"] == 1 and dash["counts"]["classes"] == 1 and dash["counts"]["teachers"] == 1

    founder = _login(client, "founder")
    assert {e["id"] for e in client.get("/api/v1/admin/exams", headers=founder).json()} == {ea.id, eb.id}
    assert {s["id"] for s in client.get("/api/v1/admin/students", headers=founder).json()} == {sa.id, sb.id}


def test_director_cannot_touch_other_school(client, db_session):
    a, b, subject, _d, _f = _setup(db_session)
    sb = make_student(db_session, b)
    eb = make_exam(db_session, b, subject)
    tb = make_teacher(db_session)
    db_session.add(TeacherClassSubject(teacher_id=tb.id, class_id=b.id, subject_id=subject.id))
    db_session.commit()
    h = _login(client, "dir_a")
    assert client.get(f"/api/v1/admin/exams/{eb.id}", headers=h).status_code == 404
    assert client.delete(f"/api/v1/admin/exams/{eb.id}", headers=h).status_code == 404
    assert client.get(f"/api/v1/admin/classes/{b.id}", headers=h).status_code == 404
    assert client.put(f"/api/v1/admin/classes/{b.id}", json={"display_name": "x"}, headers=h).status_code == 404
    assert client.get(f"/api/v1/admin/students/{sb.id}/performance", headers=h).status_code == 404
    assert client.put(f"/api/v1/admin/students/{sb.id}", json={"full_name": "x"}, headers=h).status_code == 404
    assert client.get(f"/api/v1/admin/classes/{b.id}/overall-ranking", headers=h).status_code == 404
    assert client.get(f"/api/v1/admin/classes/{b.id}/subjects/{subject.id}/performance", headers=h).status_code == 404
    assert client.put(f"/api/v1/admin/teachers/{tb.id}", json={"full_name": "x"}, headers=h).status_code == 404
    new_exam = {"title": "T", "subject_id": subject.id, "class_id": b.id}
    assert client.post("/api/v1/admin/exams", json=new_exam, headers=h).status_code == 404
    # moving an own student into the other school's class is refused too
    sa = make_student(db_session, a)
    db_session.commit()
    assert client.put(f"/api/v1/admin/students/{sa.id}", json={"class_id": b.id}, headers=h).status_code == 404
    # founder-only actions
    assert client.post("/api/v1/admin/schools", json={"name": "Yangi"}, headers=h).status_code == 403
    assert client.put(f"/api/v1/admin/subjects/{subject.id}", json={"name": "Boshqa"}, headers=h).status_code == 403


def test_director_creates_in_own_school(client, db_session):
    a, b, subject, _d, _f = _setup(db_session)
    h = _login(client, "dir_a")
    resp = client.post("/api/v1/admin/classes", json={"grade_level": 5, "label": "R", "display_name": "5-R"}, headers=h)
    assert resp.status_code == 201, resp.text
    assert db_session.get(Class, resp.json()["id"]).school_id == a.school_id
    resp = client.post("/api/v1/admin/classes",
                       json={"grade_level": 5, "label": "Q", "display_name": "5-Q", "school_id": b.school_id}, headers=h)
    assert resp.status_code == 404
    resp = client.post("/api/v1/admin/teachers", json={"username": "newt", "password": "secret123", "full_name": "Yangi Ustoz"}, headers=h)
    assert resp.status_code == 201, resp.text
    tid = resp.json()["id"]
    assert tid in [t["id"] for t in client.get("/api/v1/admin/teachers", headers=h).json()]   # sinfsiz ham ko'rinadi
    ok = client.post(f"/api/v1/admin/teachers/{tid}/class-subjects",
                     json={"teacher_id": tid, "class_id": a.id, "subject_id": subject.id}, headers=h)
    assert ok.status_code == 201, ok.text
    bad = client.post(f"/api/v1/admin/teachers/{tid}/class-subjects",
                      json={"teacher_id": tid, "class_id": b.id, "subject_id": subject.id}, headers=h)
    assert bad.status_code == 404


def test_grade_and_school_rankings_stay_inside_one_school(client, db_session):
    a, b, subject, _d, _f = _setup(db_session)
    sa, sb = make_student(db_session, a, full_name="A talaba"), make_student(db_session, b, full_name="B talaba")
    db_session.commit()
    _take_and_score(db_session, _make_scored_exam(db_session, a, subject), sa, 2, 4)
    _take_and_score(db_session, _make_scored_exam(db_session, b, subject), sb, 4, 4)

    director = _login(client, "dir_a")
    for url in ("/api/v1/admin/grades/8/overall-ranking", "/api/v1/admin/school/overall-ranking"):
        rows = client.get(url, headers=director).json()["rankings"]
        assert [r["student_id"] for r in rows] == [sa.id], url
        assert client.get(url, params={"school_id": b.school_id}, headers=director).status_code == 404

    founder = _login(client, "founder")
    rows = client.get("/api/v1/admin/grades/8/overall-ranking", params={"school_id": b.school_id}, headers=founder).json()["rankings"]
    assert [r["student_id"] for r in rows] == [sb.id]
    rows = client.get("/api/v1/admin/school/overall-ranking", params={"school_id": a.school_id}, headers=founder).json()["rankings"]
    assert [r["student_id"] for r in rows] == [sa.id]
    # no school given: the founder gets one school, never both mixed
    rows = client.get("/api/v1/admin/grades/8/overall-ranking", headers=founder).json()["rankings"]
    assert len(rows) == 1


def test_delete_teacher_with_leftover_upload(client, db_session):
    """A teacher whose uploaded file's exam was deleted can still be removed (was a 500: FK on exam_uploads)."""
    from app.models.exam import ExamUpload, UploadFileType, UploadStatus
    from app.models.user import Teacher
    _a, _b, _s, _d, _f = _setup(db_session)
    teacher = make_teacher(db_session)
    db_session.add(ExamUpload(uploaded_by_id=teacher.user_id, original_filename="x.docx", file_type=UploadFileType.docx,
                              storage_key="k", status=UploadStatus.parsed))
    db_session.commit()
    resp = client.delete(f"/api/v1/admin/teachers/{teacher.id}", headers=_login(client, "founder"))
    assert resp.status_code == 204, resp.text
    assert db_session.get(Teacher, teacher.id) is None
