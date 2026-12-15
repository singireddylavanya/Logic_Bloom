from datetime import date, datetime, timedelta
from typing import Any, Dict, List
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.models import (
    LearningActivity,
    LessonProgress,
    Problem,
    Student,
    Submission,
    TheoryLesson,
    Topic,
    TopicProgress,
)


class ProgressService:
    """Computes real student dashboard, progress, and results analytics from SQLite."""

    @staticmethod
    def recompute_topic_progress(db: Session, student_id: int, topic_id: int) -> TopicProgress:
        tp = (
            db.query(TopicProgress)
            .filter(TopicProgress.student_id == student_id, TopicProgress.topic_id == topic_id)
            .first()
        )
        if not tp:
            tp = TopicProgress(student_id=student_id, topic_id=topic_id)
            db.add(tp)

        problem_ids = [
            pid for (pid,) in db.query(Problem.id).filter(Problem.topic_id == topic_id).all()
        ]
        if problem_ids:
            solved_count = (
                db.query(func.count(func.distinct(Submission.problem_id)))
                .filter(
                    Submission.student_id == student_id,
                    Submission.problem_id.in_(problem_ids),
                    Submission.verdict == "Accepted",
                )
                .scalar()
                or 0
            )
            attempted_count = (
                db.query(func.count(func.distinct(Submission.problem_id)))
                .filter(
                    Submission.student_id == student_id,
                    Submission.problem_id.in_(problem_ids),
                )
                .scalar()
                or 0
            )
        else:
            solved_count = 0
            attempted_count = 0

        lesson_ids = [
            lid for (lid,) in db.query(TheoryLesson.id).filter(TheoryLesson.topic_id == topic_id).all()
        ]
        completed_lessons = 0
        if lesson_ids:
            completed_lessons = (
                db.query(func.count(LessonProgress.id))
                .filter(
                    LessonProgress.student_id == student_id,
                    LessonProgress.lesson_id.in_(lesson_ids),
                    LessonProgress.is_completed == True,
                )
                .scalar()
                or 0
            )

        tp.solved_count = solved_count
        tp.attempted_count = attempted_count
        tp.completed_lessons = completed_lessons
        tp.is_completed = (len(problem_ids) > 0 and solved_count >= len(problem_ids)) and (
            len(lesson_ids) == 0 or completed_lessons >= len(lesson_ids)
        )
        tp.last_accessed_at = datetime.utcnow()
        db.commit()
        db.refresh(tp)
        return tp

    @classmethod
    def get_topic_summaries(cls, db: Session, student: Student) -> List[Dict[str, Any]]:
        topics = db.query(Topic).order_by(Topic.order_index.asc()).all()

        # Precompute counts in batch queries
        problem_counts = dict(
            db.query(Problem.topic_id, func.count(Problem.id)).group_by(Problem.topic_id).all()
        )
        diff_rows = (
            db.query(Problem.topic_id, Problem.difficulty, func.count(Problem.id))
            .group_by(Problem.topic_id, Problem.difficulty)
            .all()
        )
        diff_map: Dict[int, Dict[str, int]] = {}
        for tid, diff, cnt in diff_rows:
            diff_map.setdefault(tid, {"Basic": 0, "Intermediate": 0, "Advanced": 0})[diff] = cnt

        lesson_counts = dict(
            db.query(TheoryLesson.topic_id, func.count(TheoryLesson.id)).group_by(TheoryLesson.topic_id).all()
        )
        tp_map = {
            tp.topic_id: tp
            for tp in db.query(TopicProgress).filter(TopicProgress.student_id == student.id).all()
        }

        summaries = []
        for t in topics:
            tp = tp_map.get(t.id)
            total_p = problem_counts.get(t.id, 0)
            total_l = lesson_counts.get(t.id, 0)
            summaries.append(
                {
                    "id": t.id,
                    "slug": t.slug,
                    "title": t.title,
                    "short_title": t.short_title,
                    "order_index": t.order_index,
                    "level": t.level,
                    "description": t.description,
                    "icon_name": t.icon_name,
                    "estimated_hours": t.estimated_hours,
                    "total_problems": total_p,
                    "solved_problems": tp.solved_count if tp else 0,
                    "attempted_problems": tp.attempted_count if tp else 0,
                    "total_lessons": total_l,
                    "completed_lessons": tp.completed_lessons if tp else 0,
                    "is_completed": tp.is_completed if tp else False,
                    "is_current": (student.current_topic_id == t.id),
                    "difficulty_counts": diff_map.get(
                        t.id, {"Basic": 0, "Intermediate": 0, "Advanced": 0}
                    ),
                }
            )
        return summaries

    @classmethod
    def get_progress_overview(cls, db: Session, student: Student) -> Dict[str, Any]:
        topic_summaries = cls.get_topic_summaries(db, student)
        total_topics = len(topic_summaries)
        completed_topics = sum(1 for t in topic_summaries if t["is_completed"])
        total_questions = sum(t["total_problems"] for t in topic_summaries)
        solved_questions = sum(t["solved_problems"] for t in topic_summaries)
        total_lessons = sum(t["total_lessons"] for t in topic_summaries)
        completed_lessons = sum(t["completed_lessons"] for t in topic_summaries)

        total_steps = total_questions + total_lessons
        completed_steps = solved_questions + completed_lessons
        overall_percentage = round((completed_steps / total_steps) * 100, 1) if total_steps > 0 else 0.0

        current_topic = next((t for t in topic_summaries if t["is_current"]), None)
        if not current_topic and topic_summaries:
            current_topic = next((t for t in topic_summaries if not t["is_completed"]), topic_summaries[0])

        # Daily activity heatmap for last 56 days (8 weeks)
        today = date.today()
        start_day = today - timedelta(days=55)
        rows = (
            db.query(LearningActivity.activity_date, func.count(LearningActivity.id))
            .filter(
                LearningActivity.student_id == student.id,
                LearningActivity.activity_date >= start_day,
            )
            .group_by(LearningActivity.activity_date)
            .all()
        )
        day_counts = {d.isoformat(): c for d, c in rows}
        daily_activity = []
        for offset in range(56):
            d = start_day + timedelta(days=offset)
            daily_activity.append(
                {
                    "date": d.isoformat(),
                    "weekday": d.strftime("%a"),
                    "count": day_counts.get(d.isoformat(), 0),
                }
            )

        # Weekly activity (last 7 days)
        week_start = today - timedelta(days=6)
        weekly_activity = [d for d in daily_activity if d["date"] >= week_start.isoformat()]

        recent_activities = (
            db.query(LearningActivity)
            .filter(LearningActivity.student_id == student.id)
            .order_by(LearningActivity.created_at.desc())
            .limit(10)
            .all()
        )

        return {
            "overall_percentage": overall_percentage,
            "completed_steps": completed_steps,
            "total_steps": total_steps,
            "total_topics": total_topics,
            "completed_topics": completed_topics,
            "total_questions": total_questions,
            "solved_questions": solved_questions,
            "pending_questions": max(0, total_questions - solved_questions),
            "total_lessons": total_lessons,
            "completed_lessons": completed_lessons,
            "current_topic": current_topic,
            "topics": topic_summaries,
            "daily_activity": daily_activity,
            "weekly_activity": weekly_activity,
            "recent_activities": [
                {
                    "id": a.id,
                    "activity_type": a.activity_type,
                    "title": a.title,
                    "status": a.status,
                    "topic_id": a.topic_id,
                    "problem_id": a.problem_id,
                    "created_at": a.created_at.isoformat(),
                }
                for a in recent_activities
            ],
        }

    @classmethod
    def get_results_analytics(cls, db: Session, student: Student) -> Dict[str, Any]:
        submissions = (
            db.query(Submission)
            .filter(Submission.student_id == student.id)
            .order_by(Submission.created_at.desc())
            .all()
        )

        total_submissions = len(submissions)
        accepted_submissions = sum(1 for s in submissions if s.verdict == "Accepted")
        wrong_answers = sum(1 for s in submissions if s.verdict == "Wrong Answer")
        other_errors = total_submissions - accepted_submissions - wrong_answers

        attempted_ids = {s.problem_id for s in submissions}
        solved_ids = {s.problem_id for s in submissions if s.verdict == "Accepted"}

        accuracy = round((accepted_submissions / total_submissions) * 100, 1) if total_submissions > 0 else 0.0

        # Topic-wise & difficulty-wise breakdown
        topics = db.query(Topic).order_by(Topic.order_index.asc()).all()
        all_problems = db.query(Problem).all()
        prob_by_id = {p.id: p for p in all_problems}

        topic_perf = []
        for t in topics:
            t_probs = [p for p in all_problems if p.topic_id == t.id]
            t_solved = sum(1 for p in t_probs if p.id in solved_ids)
            t_attempted = sum(1 for p in t_probs if p.id in attempted_ids)
            topic_perf.append(
                {
                    "topic_id": t.id,
                    "topic_title": t.title,
                    "total": len(t_probs),
                    "attempted": t_attempted,
                    "solved": t_solved,
                    "percentage": round((t_solved / len(t_probs)) * 100, 1) if t_probs else 0.0,
                }
            )

        diff_perf = []
        for diff in ("Basic", "Intermediate", "Advanced"):
            d_probs = [p for p in all_problems if p.difficulty == diff]
            d_solved = sum(1 for p in d_probs if p.id in solved_ids)
            d_attempted = sum(1 for p in d_probs if p.id in attempted_ids)
            diff_perf.append(
                {
                    "difficulty": diff,
                    "total": len(d_probs),
                    "attempted": d_attempted,
                    "solved": d_solved,
                    "percentage": round((d_solved / len(d_probs)) * 100, 1) if d_probs else 0.0,
                }
            )

        # Question history (latest verdict per attempted problem)
        latest_by_problem: Dict[int, Submission] = {}
        for s in submissions:
            if s.problem_id not in latest_by_problem:
                latest_by_problem[s.problem_id] = s

        topic_title_map = {t.id: t.title for t in topics}
        question_history = []
        for pid, sub in latest_by_problem.items():
            p = prob_by_id.get(pid)
            if not p:
                continue
            question_history.append(
                {
                    "problem_id": p.id,
                    "question_code": p.question_code,
                    "title": p.title,
                    "topic_id": p.topic_id,
                    "topic_title": topic_title_map.get(p.topic_id, ""),
                    "difficulty": p.difficulty,
                    "verdict": sub.verdict,
                    "passed_cases": sub.passed_cases,
                    "total_cases": sub.total_cases,
                    "last_submitted_at": sub.created_at.isoformat(),
                }
            )

        recent_submissions = []
        for s in submissions[:25]:
            p = prob_by_id.get(s.problem_id)
            recent_submissions.append(
                {
                    "id": s.id,
                    "problem_id": s.problem_id,
                    "question_code": p.question_code if p else "",
                    "problem_title": p.title if p else "",
                    "topic_id": p.topic_id if p else 0,
                    "topic_title": topic_title_map.get(p.topic_id, "") if p else "",
                    "difficulty": p.difficulty if p else "",
                    "verdict": s.verdict,
                    "passed_cases": s.passed_cases,
                    "total_cases": s.total_cases,
                    "execution_time_ms": s.execution_time_ms,
                    "output_summary": s.output_summary,
                    "created_at": s.created_at.isoformat(),
                }
            )

        progress_overview = cls.get_progress_overview(db, student)

        return {
            "total_questions": len(all_problems),
            "total_attempted": len(attempted_ids),
            "solved_questions": len(solved_ids),
            "pending_questions": max(0, len(all_problems) - len(solved_ids)),
            "total_submissions": total_submissions,
            "accepted_submissions": accepted_submissions,
            "wrong_answers": wrong_answers,
            "other_errors": other_errors,
            "accuracy_percentage": accuracy,
            "learning_progress_percentage": progress_overview["overall_percentage"],
            "topic_performance": topic_perf,
            "difficulty_performance": diff_perf,
            "recent_submissions": recent_submissions,
            "question_history": question_history,
        }
