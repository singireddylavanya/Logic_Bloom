"""Database initialization, 455-question distribution validation, and seeding."""

import sys
from collections import Counter
from typing import Dict, List, Tuple

from app.database.migrations import ensure_schema_migrations
from app.database.session import Base, SessionLocal, engine
from app.models.models import (
    Problem,
    Student,
    TestCase,
    TheoryLesson,
    Topic,
    TopicProgress,
)
from app.seed.theory_enrichment import THEORY_ENRICHMENT
from app.seed.topics_data import LESSONS, TOPICS
from app.seed.questions import (
    q01_fundamentals,
    q02_conditionals,
    q03_loops_patterns,
    q04_strings,
    q05_lists_tuples_sets,
    q06_dictionaries,
    q07_functions_recursion,
    q08_advanced_python,
    q09_searching_sorting,
    q10_dsa,
)

EXPECTED_DISTRIBUTION: Dict[str, Dict[str, int]] = {
    "python-fundamentals": {"Basic": 15, "Intermediate": 10, "Advanced": 5, "Total": 30},
    "conditional-statements": {"Basic": 15, "Intermediate": 15, "Advanced": 10, "Total": 40},
    "loops-and-patterns": {"Basic": 20, "Intermediate": 20, "Advanced": 10, "Total": 50},
    "strings": {"Basic": 15, "Intermediate": 20, "Advanced": 15, "Total": 50},
    "lists-tuples-sets": {"Basic": 20, "Intermediate": 20, "Advanced": 10, "Total": 50},
    "dictionaries": {"Basic": 15, "Intermediate": 20, "Advanced": 10, "Total": 45},
    "functions-and-recursion": {"Basic": 15, "Intermediate": 20, "Advanced": 15, "Total": 50},
    "advanced-python": {"Basic": 10, "Intermediate": 15, "Advanced": 10, "Total": 35},
    "searching-and-sorting": {"Basic": 10, "Intermediate": 15, "Advanced": 15, "Total": 40},
    "dsa-problem-solving": {"Basic": 15, "Intermediate": 25, "Advanced": 25, "Total": 65},
}


def collect_all_questions() -> List[dict]:
    modules = [
        q01_fundamentals,
        q02_conditionals,
        q03_loops_patterns,
        q04_strings,
        q05_lists_tuples_sets,
        q06_dictionaries,
        q07_functions_recursion,
        q08_advanced_python,
        q09_searching_sorting,
        q10_dsa,
    ]
    all_q: List[dict] = []
    for mod in modules:
        all_q.extend(mod.QUESTIONS)
    return all_q


def validate_question_bank(questions: List[dict]) -> Tuple[bool, Dict[str, Dict[str, int]]]:
    if len(questions) != 455:
        raise ValueError(f"Expected exactly 455 questions, got {len(questions)}")

    titles = [q["title"].strip().lower() for q in questions]
    codes = [q["question_code"].strip() for q in questions]
    slugs = [q["slug"].strip() for q in questions]

    if len(set(titles)) != 455:
        dupes = [t for t, c in Counter(titles).items() if c > 1]
        raise ValueError(f"Duplicate question titles found: {dupes}")
    if len(set(codes)) != 455:
        dupes = [c for c, cnt in Counter(codes).items() if cnt > 1]
        raise ValueError(f"Duplicate question codes found: {dupes}")
    if len(set(slugs)) != 455:
        dupes = [s for s, cnt in Counter(slugs).items() if cnt > 1]
        raise ValueError(f"Duplicate question slugs found: {dupes}")

    actual: Dict[str, Dict[str, int]] = {}
    for slug in EXPECTED_DISTRIBUTION:
        actual[slug] = {"Basic": 0, "Intermediate": 0, "Advanced": 0, "Total": 0}

    for q in questions:
        tslug = q["topic_slug"]
        diff = q["difficulty"]
        if tslug not in actual:
            raise ValueError(f"Unknown topic slug in question {q['question_code']}: {tslug}")
        if diff not in ("Basic", "Intermediate", "Advanced"):
            raise ValueError(f"Invalid difficulty in {q['question_code']}: {diff}")
        if not q.get("public_test_cases") or not q.get("hidden_test_cases"):
            raise ValueError(f"Missing public or hidden test cases in {q['question_code']}")
        actual[tslug][diff] += 1
        actual[tslug]["Total"] += 1

    for slug, expected in EXPECTED_DISTRIBUTION.items():
        if actual[slug] != expected:
            raise ValueError(
                f"Distribution mismatch for '{slug}': expected {expected}, got {actual[slug]}"
            )

    total_basic = sum(v["Basic"] for v in actual.values())
    total_inter = sum(v["Intermediate"] for v in actual.values())
    total_adv = sum(v["Advanced"] for v in actual.values())
    if (total_basic, total_inter, total_adv) != (150, 180, 125):
        raise ValueError(
            f"Overall difficulty mismatch: Basic={total_basic}, Intermediate={total_inter}, Advanced={total_adv}"
        )

    return True, actual


def init_and_seed() -> None:
    questions = collect_all_questions()
    _, report = validate_question_bank(questions)

    Base.metadata.create_all(bind=engine)
    ensure_schema_migrations(engine)
    db = SessionLocal()
    try:
        # 1. Topics
        topic_map: Dict[str, Topic] = {}
        for tdata in TOPICS:
            topic = db.query(Topic).filter(Topic.slug == tdata["slug"]).first()
            if not topic:
                topic = Topic(**tdata)
                db.add(topic)
                db.flush()
            else:
                for k, v in tdata.items():
                    setattr(topic, k, v)
            topic_map[tdata["slug"]] = topic

        # 2. Theory Lessons (sync per topic with full 18-section enrichment)
        for ldata in LESSONS:
            topic = topic_map[ldata["topic_slug"]]
            lesson = (
                db.query(TheoryLesson)
                .filter(
                    TheoryLesson.topic_id == topic.id,
                    TheoryLesson.order_index == ldata["order_index"],
                )
                .first()
            )
            fields = {k: v for k, v in ldata.items() if k != "topic_slug"}
            extra = THEORY_ENRICHMENT.get((ldata["topic_slug"], ldata["order_index"]), {})
            fields.update(extra)
            if not lesson:
                lesson = TheoryLesson(topic_id=topic.id, **fields)
                db.add(lesson)
            else:
                for k, v in fields.items():
                    setattr(lesson, k, v)
        db.flush()

        # 3. Problems & TestCases
        per_topic_counter: Dict[str, int] = {}
        for qdata in questions:
            tslug = qdata["topic_slug"]
            per_topic_counter[tslug] = per_topic_counter.get(tslug, 0) + 1
            order_in_topic = per_topic_counter[tslug]
            topic = topic_map[tslug]

            problem = (
                db.query(Problem)
                .filter(Problem.question_code == qdata["question_code"])
                .first()
            )
            if not problem:
                problem = Problem(
                    question_code=qdata["question_code"],
                    slug=qdata["slug"],
                    topic_id=topic.id,
                    order_in_topic=order_in_topic,
                    title=qdata["title"],
                    difficulty=qdata["difficulty"],
                    description=qdata["description"],
                    input_format=qdata["input_format"],
                    output_format=qdata["output_format"],
                    constraints=qdata["constraints"],
                    sample_input=qdata["sample_input"],
                    sample_output=qdata["sample_output"],
                    sample_explanation=qdata["sample_explanation"],
                    starter_code=qdata["starter_code"],
                    related_concepts=qdata["related_concepts"],
                )
                db.add(problem)
                db.flush()

                idx = 1
                for tc in qdata["public_test_cases"] + qdata["hidden_test_cases"]:
                    db.add(
                        TestCase(
                            problem_id=problem.id,
                            order_index=idx,
                            input_data=tc["input_data"],
                            expected_output=tc["expected_output"],
                            is_hidden=tc["is_hidden"],
                        )
                    )
                    idx += 1

        # 4. Preserve existing students and ensure they have TopicProgress rows
        existing_students = db.query(Student).all()
        for student in existing_students:
            for slug, topic in topic_map.items():
                tp = (
                    db.query(TopicProgress)
                    .filter(TopicProgress.student_id == student.id, TopicProgress.topic_id == topic.id)
                    .first()
                )
                if not tp:
                    db.add(
                        TopicProgress(
                            student_id=student.id,
                            topic_id=topic.id,
                            solved_count=0,
                            attempted_count=0,
                            completed_lessons=0,
                            is_completed=False,
                        )
                    )

        db.commit()

        # Verify database counts
        db_topics = db.query(Topic).count()
        db_lessons = db.query(TheoryLesson).count()
        db_problems = db.query(Problem).count()
        db_cases = db.query(TestCase).count()
        print("LogicBloom Database Seeded Successfully!")
        print(f"Topics: {db_topics} | Lessons: {db_lessons} | Problems: {db_problems} | TestCases: {db_cases}")
        for slug, counts in report.items():
            print(
                f"  - {slug:24s}: Basic={counts['Basic']:2d}, "
                f"Intermediate={counts['Intermediate']:2d}, Advanced={counts['Advanced']:2d}, Total={counts['Total']:2d}"
            )
    finally:
        db.close()


if __name__ == "__main__":
    try:
        init_and_seed()
    except Exception as exc:
        print(f"ERROR during seeding: {exc}", file=sys.stderr)
        sys.exit(1)
