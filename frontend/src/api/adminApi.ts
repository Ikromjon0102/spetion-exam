import { apiClient } from "./client";

export interface ClassOut {
  id: number;
  grade_level: number;
  label: string;
  display_name: string;
  school_id?: number | null;
  school_name?: string | null;
  homeroom_teacher_id: number | null;
  homeroom_teacher_name: string | null;
}

export interface ClassSubjectAssignment {
  subject_id: number;
  subject_name: string;
  teacher_id: number;
  teacher_name: string;
}

export interface ClassDetail extends ClassOut {
  student_count: number;
  can_manage_students: boolean;
  subject_assignments: ClassSubjectAssignment[];
}

export interface SubjectOut {
  id: number;
  name: string;
  code: string | null;
}

export interface TeacherAssignment {
  id: number;
  class_id: number;
  class_name: string;
  subject_id: number;
  subject_name: string;
}

export interface StudentRow {
  id: number;
  user_id: number;
  username: string;
  full_name: string;
  class_id: number;
  class_name: string;
  student_code: string;
  is_active: boolean;
}

export interface TeacherRow {
  id: number;
  user_id: number;
  username: string;
  full_name: string;
  subject_id: number | null;
  is_active: boolean;
}

export interface ExamUpload {
  id: number;
  original_filename: string;
  file_type: string;
  status: "pending" | "parsing" | "parsed" | "parse_failed";
  parse_error: string | null;
  created_at: string;
  exam_id: number | null;
}

export type ExamPhase = "draft" | "upcoming" | "live" | "finished";
export type ExamType = "nazorat" | "chorak";
export type SectionKind = "asosiy" | "majburiy";

/** One subject block of a chorak exam, with how far along it is. */
export interface ExamSection {
  id: number;
  subject_id: number;
  subject_name: string;
  kind: SectionKind;
  order_index: number;
  question_count: number; // how many the block must have
  points_per_question: number;
  actual_count: number;
  needs_review_count: number;
  is_ready: boolean;
  can_edit: boolean; // may the signed-in user write this block
  teacher_names: string[];
}

export interface ExamSummary {
  id: number;
  title: string;
  subject_id: number;
  subject_name: string;
  class_id: number;
  class_name: string;
  status: string;
  start_at: string | null;
  end_at: string | null;
  duration_minutes: number;
  total_points: number | null;
  question_count: number;
  needs_review_count: number;
  expected_question_count: number | null;
  // Derived server-side from the time window (Exam.status alone stays
  // "scheduled" for ever), so last week's exams don't look upcoming.
  phase: ExamPhase;
  archived_at: string | null;
  can_archive: boolean;
  can_edit: boolean;
  exam_type: ExamType;
  quarter: number | null;
  sections: ExamSection[];
  // Exam-wide actions (schedule, publish, close, delete, copy). On a chorak
  // exam only an admin has them; a block's teacher edits their block only.
  can_administer: boolean;
}

export interface QuestionOption {
  id: number;
  order_index: number;
  option_text: string;
  option_image_key: string | null;
  is_correct: boolean;
}

export interface Question {
  id: number;
  order_index: number;
  question_type: string;
  prompt_text: string;
  prompt_image_key: string | null;
  points: number;
  source: string;
  needs_review: boolean;
  parse_confidence: "high" | "low" | null;
  reference_answer: string | null;
  section_id: number | null;
  options: QuestionOption[];
}

export interface ExamDetail extends ExamSummary {
  questions: Question[];
}

export interface AttemptMonitor {
  student_id: number;
  full_name: string;
  status: string;
  started_at: string | null;
  deadline_at: string | null;
  submitted_at: string | null;
  score: number | null;
  // written answers the AI could not grade, waiting for the teacher
  pending_manual_count: number;
}

export interface ClassRankingRow {
  rank_in_class: number;
  student_id: number;
  full_name: string;
  score: number;
  max_score: number;
  percentile: number | null;
}

export interface ClassRanking {
  exam_id: number;
  exam_title: string;
  rankings: ClassRankingRow[];
}

export interface OverallRankingRow {
  rank: number;
  student_id: number;
  full_name: string;
  class_id: number;
  class_name: string;
  exams_taken_count: number;
  average_percent: number;
}

export interface OverallRanking {
  scope: "class" | "grade" | "school";
  class_id: number | null;
  class_name: string | null;
  grade_level: number | null;
  rankings: OverallRankingRow[];
}

/** Which exams an overall ranking counts: everything, or one kind only. */
export type RankingExamType = "all" | ExamType;

function examTypeParams(examType: RankingExamType) {
  return examType === "all" ? undefined : { params: { exam_type: examType } };
}

export async function getClassOverallRanking(classId: number, examType: RankingExamType = "all"): Promise<OverallRanking> {
  const { data } = await apiClient.get<OverallRanking>(
    `/admin/classes/${classId}/overall-ranking`,
    examTypeParams(examType)
  );
  return data;
}

/** Grade / school-wide rankings stay inside one school (tashkilot). A school
 * admin always gets their own; the founder passes `schoolId`. */
function rankingParams(examType: RankingExamType, schoolId?: number | null) {
  const params: Record<string, string | number> = {};
  if (examType !== "all") params.exam_type = examType;
  if (schoolId) params.school_id = schoolId;
  return { params };
}

export async function getGradeOverallRanking(
  gradeLevel: number,
  examType: RankingExamType = "all",
  schoolId?: number | null
): Promise<OverallRanking> {
  const { data } = await apiClient.get<OverallRanking>(
    `/admin/grades/${gradeLevel}/overall-ranking`,
    rankingParams(examType, schoolId)
  );
  return data;
}

export async function getSchoolOverallRanking(
  examType: RankingExamType = "all",
  schoolId?: number | null
): Promise<OverallRanking> {
  const { data } = await apiClient.get<OverallRanking>("/admin/school/overall-ranking", rankingParams(examType, schoolId));
  return data;
}

export interface DailyResultsExam {
  exam_id: number;
  exam_title: string;
  subject_name: string;
  end_at: string | null;
  question_count: number;
  max_score: number;
}

export interface DailyStudentRow {
  // null for a student who took none of today's exams — still listed (the
  // full class roster is always shown), just with no numeric rank.
  rank: number | null;
  student_id: number;
  full_name: string;
  // Aligned index-for-index with DailyClassResults.exams — null means this
  // student has no score for that particular exam (didn't take it).
  scores: (number | null)[];
  // Points earned / possible, summed only over exams this student took —
  // not a raw point sum, since exams aren't all worth the same total.
  // null (not 0) when the student took none of today's exams.
  percent: number | null;
}

export interface DailyClassResults {
  class_id: number;
  class_name: string;
  date: string;
  exams: DailyResultsExam[];
  students: DailyStudentRow[];
}

export async function getClassDailyResults(classId: number, date?: string): Promise<DailyClassResults> {
  const { data } = await apiClient.get<DailyClassResults>(`/admin/classes/${classId}/daily-results`, {
    params: date ? { date } : undefined,
  });
  return data;
}

export async function listAdminClasses(): Promise<ClassOut[]> {
  const { data } = await apiClient.get<ClassOut[]>("/admin/classes");
  return data;
}

export async function listAdminSubjects(): Promise<SubjectOut[]> {
  const { data } = await apiClient.get<SubjectOut[]>("/admin/subjects");
  return data;
}

export async function listMyAssignments(): Promise<TeacherAssignment[]> {
  const { data } = await apiClient.get<TeacherAssignment[]>("/admin/teachers/me/assignments");
  return data;
}

export interface SchoolOut {
  id: number;
  name: string;
  class_count: number;
}

export async function listSchools(): Promise<SchoolOut[]> {
  const { data } = await apiClient.get<SchoolOut[]>("/admin/schools");
  return data;
}

export async function createSchool(name: string): Promise<SchoolOut> {
  const { data } = await apiClient.post<SchoolOut>("/admin/schools", { name });
  return data;
}

export async function createClass(body: {
  grade_level: number;
  label: string;
  display_name: string;
  school_id?: number;
}): Promise<ClassOut> {
  const { data } = await apiClient.post<ClassOut>("/admin/classes", body);
  return data;
}

export async function getClassDetail(classId: number): Promise<ClassDetail> {
  const { data } = await apiClient.get<ClassDetail>(`/admin/classes/${classId}`);
  return data;
}

export async function updateClass(
  classId: number,
  body: Partial<{ grade_level: number; label: string; display_name: string; homeroom_teacher_id: number | null }>
): Promise<ClassOut> {
  const { data } = await apiClient.put<ClassOut>(`/admin/classes/${classId}`, body);
  return data;
}

export async function deleteClass(classId: number): Promise<void> {
  await apiClient.delete(`/admin/classes/${classId}`);
}

export async function createSubject(body: { name: string; code?: string }): Promise<SubjectOut> {
  const { data } = await apiClient.post<SubjectOut>("/admin/subjects", body);
  return data;
}

export async function updateSubject(
  subjectId: number,
  body: Partial<{ name: string; code: string | null }>
): Promise<SubjectOut> {
  const { data } = await apiClient.put<SubjectOut>(`/admin/subjects/${subjectId}`, body);
  return data;
}

export async function deleteSubject(subjectId: number): Promise<void> {
  await apiClient.delete(`/admin/subjects/${subjectId}`);
}

export async function listAdminStudents(classId?: number): Promise<StudentRow[]> {
  const { data } = await apiClient.get<StudentRow[]>("/admin/students", {
    params: classId ? { class_id: classId } : undefined,
  });
  return data;
}

export async function createAdminStudent(body: {
  username: string;
  password: string;
  full_name: string;
  class_id: number;
  student_code: string;
}): Promise<StudentRow> {
  const { data } = await apiClient.post<StudentRow>("/admin/students", body);
  return data;
}

export async function updateAdminStudent(
  studentId: number,
  body: Partial<{ full_name: string; class_id: number; is_active: boolean }>
): Promise<StudentRow> {
  const { data } = await apiClient.put<StudentRow>(`/admin/students/${studentId}`, body);
  return data;
}

export async function deleteAdminStudent(studentId: number): Promise<void> {
  await apiClient.delete(`/admin/students/${studentId}`);
}

export interface BulkImportedStudent {
  full_name: string;
  username: string;
  password: string;
}

export interface BulkImportResult {
  created: BulkImportedStudent[];
  errors: string[];
}

export async function bulkImportStudents(classId: number, fullNames: string[]): Promise<BulkImportResult> {
  const { data } = await apiClient.post<BulkImportResult>("/admin/students/bulk-import", {
    class_id: classId,
    full_names: fullNames,
  });
  return data;
}

export async function resetClassPasswords(classId: number, newPassword: string): Promise<{ updated_count: number }> {
  const { data } = await apiClient.post<{ updated_count: number }>(`/admin/classes/${classId}/reset-password`, {
    new_password: newPassword,
  });
  return data;
}

export async function listAdminTeachers(): Promise<TeacherRow[]> {
  const { data } = await apiClient.get<TeacherRow[]>("/admin/teachers");
  return data;
}

export async function createAdminTeacher(body: {
  username: string;
  password: string;
  full_name: string;
  subject_id?: number;
}): Promise<TeacherRow> {
  const { data } = await apiClient.post<TeacherRow>("/admin/teachers", body);
  return data;
}

export async function updateAdminTeacher(
  teacherId: number,
  body: Partial<{ full_name: string; subject_id: number; is_active: boolean }>
): Promise<TeacherRow> {
  const { data } = await apiClient.put<TeacherRow>(`/admin/teachers/${teacherId}`, body);
  return data;
}

export async function deleteAdminTeacher(teacherId: number): Promise<void> {
  await apiClient.delete(`/admin/teachers/${teacherId}`);
}

export async function listTeacherAssignments(teacherId: number): Promise<TeacherAssignment[]> {
  const { data } = await apiClient.get<TeacherAssignment[]>(`/admin/teachers/${teacherId}/assignments`);
  return data;
}

export async function addTeacherAssignment(
  teacherId: number,
  classId: number,
  subjectId: number
): Promise<TeacherAssignment> {
  const { data } = await apiClient.post<TeacherAssignment>(`/admin/teachers/${teacherId}/class-subjects`, {
    teacher_id: teacherId,
    class_id: classId,
    subject_id: subjectId,
  });
  return data;
}

export async function removeTeacherAssignment(teacherId: number, linkId: number): Promise<void> {
  await apiClient.delete(`/admin/teachers/${teacherId}/class-subjects/${linkId}`);
}

export async function uploadExamFile(
  file: File,
  subjectId: number,
  classId: number,
  title?: string,
  expectedQuestionCount?: number
): Promise<ExamUpload> {
  const form = new FormData();
  form.append("file", file);
  form.append("subject_id", String(subjectId));
  form.append("class_id", String(classId));
  if (title) form.append("title", title);
  if (expectedQuestionCount) form.append("expected_question_count", String(expectedQuestionCount));
  const { data } = await apiClient.post<ExamUpload>("/admin/exams/uploads", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}

export async function getUploadStatus(uploadId: number): Promise<ExamUpload> {
  const { data } = await apiClient.get<ExamUpload>(`/admin/exams/uploads/${uploadId}`);
  return data;
}

export async function createExam(
  title: string,
  subjectId: number,
  classId: number,
  expectedQuestionCount?: number
): Promise<ExamSummary> {
  const { data } = await apiClient.post<ExamSummary>("/admin/exams", {
    title,
    subject_id: subjectId,
    class_id: classId,
    expected_question_count: expectedQuestionCount ?? null,
  });
  return data;
}

export interface ExamListParams {
  archived?: boolean;
  subject_id?: number;
  class_id?: number;
  phase?: ExamPhase;
  q?: string;
  needs_review?: boolean;
  exam_status?: string;
  exam_type?: ExamType;
  // chorak 1-4 of the current school year (omitted = every exam)
  quarter?: number;
  limit?: number;
  offset?: number;
}

/** One page of the exam list plus the unpaged total (X-Total-Count header). */
export async function listExamsPage(params: ExamListParams): Promise<{ items: ExamSummary[]; total: number }> {
  const res = await apiClient.get<ExamSummary[]>("/admin/exams", { params });
  return { items: res.data, total: Number(res.headers["x-total-count"] ?? res.data.length) };
}

export interface ExamFacet {
  id: number;
  name: string;
  count: number;
}

export interface ExamsSummary {
  current: number;
  archived: number;
  subjects: ExamFacet[];
  classes: ExamFacet[];
}

export async function getExamsSummary(archived: boolean, quarter?: number): Promise<ExamsSummary> {
  const { data } = await apiClient.get<ExamsSummary>("/admin/exams/summary", { params: { archived, quarter } });
  return data;
}

export interface QuarterInfo {
  number: number;
  start_date: string; // YYYY-MM-DD, in the current school year
  end_date: string;
}

export interface QuartersInfo {
  school_year_start: number;
  current_number: number;
  is_default: boolean;
  quarters: QuarterInfo[];
}

export async function getQuarters(): Promise<QuartersInfo> {
  const { data } = await apiClient.get<QuartersInfo>("/admin/quarters");
  return data;
}

/** Only the month and day of each date are kept: the calendar repeats every school year. */
export async function saveQuarters(quarters: QuarterInfo[]): Promise<QuartersInfo> {
  const { data } = await apiClient.put<QuartersInfo>("/admin/quarters", { quarters });
  return data;
}

export interface ExamBulkResult {
  changed: number[];
  skipped: { exam_id: number; reason: string }[];
}

// Archive only flips a flag; results, rankings and student portfolios are untouched.
export async function archiveExams(examIds: number[]): Promise<ExamBulkResult> {
  const { data } = await apiClient.post<ExamBulkResult>("/admin/exams/archive", { exam_ids: examIds });
  return data;
}

export async function restoreExams(examIds: number[]): Promise<ExamBulkResult> {
  const { data } = await apiClient.post<ExamBulkResult>("/admin/exams/restore", { exam_ids: examIds });
  return data;
}

export async function archiveOldExams(days: number): Promise<ExamBulkResult> {
  const { data } = await apiClient.post<ExamBulkResult>("/admin/exams/archive-old", { days });
  return data;
}

export interface LiveExam {
  exam_id: number;
  title: string;
  subject_name: string;
  class_name: string;
  total: number;
  submitted: number;
  in_progress: number;
  not_started: number;
}

export interface DashboardData {
  live: LiveExam[];
  // Admin-only; null for a teacher.
  counts: { classes: number; subjects: number; students: number; teachers: number } | null;
  students_per_class: { class_id: number; class_name: string; count: number }[] | null;
}

export async function getDashboard(): Promise<DashboardData> {
  const { data } = await apiClient.get<DashboardData>("/admin/dashboard");
  return data;
}

export async function listExams(filters?: {
  exam_status?: string;
  class_id?: number;
  subject_id?: number;
}): Promise<ExamSummary[]> {
  const { data } = await apiClient.get<ExamSummary[]>("/admin/exams", { params: filters });
  return data;
}

export async function getExamDetail(examId: number): Promise<ExamDetail> {
  const { data } = await apiClient.get<ExamDetail>(`/admin/exams/${examId}`);
  return data;
}

export async function updateExam(
  examId: number,
  body: Partial<{
    title: string;
    duration_minutes: number;
    start_at: string;
    end_at: string;
    shuffle_questions: boolean;
    shuffle_options: boolean;
    expected_question_count: number | null;
    quarter: number | null;
  }>
): Promise<ExamSummary> {
  const { data } = await apiClient.put<ExamSummary>(`/admin/exams/${examId}`, body);
  return data;
}

export async function deleteExam(examId: number): Promise<void> {
  await apiClient.delete(`/admin/exams/${examId}`);
}

// Admin-only on the backend (require_role("admin"), not teacher) — removes
// one student's attempt at an exam (e.g. a staff member's own test run)
// and re-derives their StudentSubjectStats/the class's ranks from what's
// left, rather than leaving those derived tables stale.
export async function deleteAttempt(examId: number, studentId: number): Promise<void> {
  await apiClient.delete(`/admin/exams/${examId}/attempts/${studentId}`);
}

export async function updateQuestion(
  examId: number,
  questionId: number,
  body: Partial<{
    prompt_text: string;
    points: number;
    needs_review: boolean;
    order_index: number;
    reference_answer: string;
  }>
): Promise<Question> {
  const { data } = await apiClient.put<Question>(`/admin/exams/${examId}/questions/${questionId}`, body);
  return data;
}

export async function updateQuestionOption(
  examId: number,
  questionId: number,
  optionId: number,
  body: Partial<{ option_text: string; is_correct: boolean }>
): Promise<QuestionOption> {
  const { data } = await apiClient.put<QuestionOption>(
    `/admin/exams/${examId}/questions/${questionId}/options/${optionId}`,
    body
  );
  return data;
}

export async function addQuestion(
  examId: number,
  body: {
    question_type?: string;
    prompt_text: string;
    points?: number;
    reference_answer?: string;
    section_id?: number | null;
    options: { option_text: string; is_correct: boolean }[];
  }
): Promise<Question> {
  const { data } = await apiClient.post<Question>(`/admin/exams/${examId}/questions`, body);
  return data;
}

export async function deleteQuestion(examId: number, questionId: number): Promise<void> {
  await apiClient.delete(`/admin/exams/${examId}/questions/${questionId}`);
}

export async function setQuestionPromptImage(examId: number, questionId: number, file: File): Promise<Question> {
  const form = new FormData();
  form.append("file", file);
  const { data } = await apiClient.post<Question>(
    `/admin/exams/${examId}/questions/${questionId}/prompt-image`,
    form
  );
  return data;
}

export async function clearQuestionPromptImage(examId: number, questionId: number): Promise<Question> {
  const { data } = await apiClient.delete<Question>(`/admin/exams/${examId}/questions/${questionId}/prompt-image`);
  return data;
}

export async function setOptionImage(
  examId: number,
  questionId: number,
  optionId: number,
  file: File
): Promise<QuestionOption> {
  const form = new FormData();
  form.append("file", file);
  const { data } = await apiClient.post<QuestionOption>(
    `/admin/exams/${examId}/questions/${questionId}/options/${optionId}/image`,
    form
  );
  return data;
}

export async function clearOptionImage(
  examId: number,
  questionId: number,
  optionId: number
): Promise<QuestionOption> {
  const { data } = await apiClient.delete<QuestionOption>(
    `/admin/exams/${examId}/questions/${questionId}/options/${optionId}/image`
  );
  return data;
}

export { questionImageUrl } from "../utils/questionImage";

export async function publishExam(examId: number): Promise<ExamSummary> {
  const { data } = await apiClient.post<ExamSummary>(`/admin/exams/${examId}/publish`);
  return data;
}

export async function closeExam(examId: number): Promise<ExamSummary> {
  const { data } = await apiClient.post<ExamSummary>(`/admin/exams/${examId}/close`);
  return data;
}

export async function duplicateExam(examId: number, classIds: number[]): Promise<ExamSummary[]> {
  const { data } = await apiClient.post<ExamSummary[]>(`/admin/exams/${examId}/duplicate`, { class_ids: classIds });
  return data;
}

export async function listExamAttempts(examId: number): Promise<AttemptMonitor[]> {
  const { data } = await apiClient.get<AttemptMonitor[]>(`/admin/exams/${examId}/attempts`);
  return data;
}

export interface AttemptAnswerReview {
  question_id: number;
  section_id: number | null;
  correct_option_text: string | null;
  question_type: string;
  prompt_text: string;
  points: number;
  reference_answer: string | null;
  selected_option_id: number | null;
  selected_option_text: string | null;
  answer_text: string | null;
  is_correct: boolean | null;
  points_awarded: number | null;
  ai_feedback: string | null;
  // "pending": the AI could not grade it — the 0 is a placeholder
  graded_by: "ai" | "teacher" | "pending" | null;
}

export async function getAttemptAnswers(examId: number, studentId: number): Promise<AttemptAnswerReview[]> {
  const { data } = await apiClient.get<AttemptAnswerReview[]>(
    `/admin/exams/${examId}/attempts/${studentId}/answers`
  );
  return data;
}

export async function overrideAttemptAnswer(
  examId: number,
  studentId: number,
  questionId: number,
  pointsAwarded: number
): Promise<AttemptAnswerReview> {
  const { data } = await apiClient.put<AttemptAnswerReview>(
    `/admin/exams/${examId}/attempts/${studentId}/answers/${questionId}`,
    { points_awarded: pointsAwarded }
  );
  return data;
}

export async function getClassRanking(examId: number): Promise<ClassRanking> {
  const { data } = await apiClient.get<ClassRanking>(`/admin/exams/${examId}/ranking`);
  return data;
}

export interface StudentPerformanceSubject {
  subject_id: number;
  subject_name: string;
  exams_taken_count: number;
  average_percent: number | null;
  trend: "improving" | "declining" | "stable" | null;
  last_exam_at: string | null;
}

export interface StudentPerformance {
  student_id: number;
  full_name: string;
  subjects: StudentPerformanceSubject[];
}

export async function getStudentPerformance(studentId: number): Promise<StudentPerformance> {
  const { data } = await apiClient.get<StudentPerformance>(`/admin/students/${studentId}/performance`);
  return data;
}

export interface SubjectHistoryPoint {
  exam_id: number;
  exam_title: string;
  exam_type: ExamType;
  score: number;
  max_score: number;
  date: string;
}

export interface SubjectHistory {
  subject_id: number;
  subject_name: string;
  exams_taken_count: number;
  average_percent: number | null;
  trend: "improving" | "declining" | "stable" | null;
  timeline: SubjectHistoryPoint[];
}

export async function getStudentSubjectHistory(studentId: number, subjectId: number): Promise<SubjectHistory> {
  const { data } = await apiClient.get<SubjectHistory>(
    `/admin/students/${studentId}/subjects/${subjectId}/history`
  );
  return data;
}

// ---- chorak exams: templates, creation, blocks, block results ----

export interface ExamTemplateSection {
  id: number;
  subject_id: number;
  subject_name: string;
  kind: SectionKind;
  order_index: number;
  question_count: number;
  points_per_question: number;
}

export interface ExamTemplate {
  id: number;
  name: string;
  duration_minutes: number;
  total_questions: number;
  total_points: number;
  sections: ExamTemplateSection[];
}

export interface ExamTemplateInput {
  name: string;
  duration_minutes: number;
  sections: { subject_id: number; kind: SectionKind; question_count: number; points_per_question: number }[];
}

export async function listExamTemplates(): Promise<ExamTemplate[]> {
  const { data } = await apiClient.get<ExamTemplate[]>("/admin/exams/templates");
  return data;
}

export async function createExamTemplate(body: ExamTemplateInput): Promise<ExamTemplate> {
  const { data } = await apiClient.post<ExamTemplate>("/admin/exams/templates", body);
  return data;
}

export async function updateExamTemplate(templateId: number, body: ExamTemplateInput): Promise<ExamTemplate> {
  const { data } = await apiClient.put<ExamTemplate>(`/admin/exams/templates/${templateId}`, body);
  return data;
}

export async function deleteExamTemplate(templateId: number): Promise<void> {
  await apiClient.delete(`/admin/exams/templates/${templateId}`);
}

/** One draft chorak exam per class, each with its own copy of the template's blocks. */
export async function createChorakExams(body: {
  title: string;
  template_id: number;
  class_ids: number[];
  quarter: number | null;
  start_at: string | null;
  end_at: string | null;
  duration_minutes: number | null;
}): Promise<ExamSummary[]> {
  const { data } = await apiClient.post<ExamSummary[]>("/admin/exams/chorak", body);
  return data;
}

export async function setSectionReady(examId: number, sectionId: number, ready: boolean): Promise<ExamSummary> {
  const { data } = await apiClient.put<ExamSummary>(`/admin/exams/${examId}/sections/${sectionId}/ready`, { ready });
  return data;
}

/** Imports a PDF/DOCX's questions into one block of an existing chorak exam. */
export async function uploadSectionFile(examId: number, sectionId: number, file: File): Promise<ExamUpload> {
  const form = new FormData();
  form.append("file", file);
  form.append("exam_id", String(examId));
  form.append("section_id", String(sectionId));
  const { data } = await apiClient.post<ExamUpload>("/admin/exams/uploads", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}

export interface SectionResults {
  exam_id: number;
  exam_title: string;
  class_name: string;
  max_total: number;
  // false for a block's teacher: they see their own blocks, not the total
  shows_total: boolean;
  sections: { section_id: number; subject_name: string; kind: SectionKind; max_score: number; question_count: number }[];
  students: {
    student_id: number;
    full_name: string;
    status: string;
    rank: number | null;
    scores: (number | null)[]; // index-aligned with `sections`
    correct_counts: (number | null)[];
    total: number | null;
  }[];
}

export async function getSectionResults(examId: number): Promise<SectionResults> {
  const { data } = await apiClient.get<SectionResults>(`/admin/exams/${examId}/section-results`);
  return data;
}

export interface QuestionStat {
  question_id: number;
  number: number;
  section_id: number | null;
  subject_name: string | null;
  question_type: string;
  prompt_text: string;
  has_image: boolean;
  points: number;
  correct: number;
  wrong: number;
  blank: number;
  correct_percent: number;
  options: { option_text: string; is_correct: boolean; picked: number }[];
}

export interface QuestionStats {
  exam_id: number;
  students_graded: number;
  questions: QuestionStat[];
}

/** How the class did on each question — what to re-teach, not just who scored low. */
export async function getQuestionStats(examId: number): Promise<QuestionStats> {
  const { data } = await apiClient.get<QuestionStats>(`/admin/exams/${examId}/question-stats`);
  return data;
}
