"""Non-destructive SQLite schema migrations preserving existing users and data."""

from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine


def ensure_schema_migrations(target_engine: Engine) -> None:
    """Safely add new columns to existing tables without dropping any user data."""
    inspector = inspect(target_engine)
    tables = set(inspector.get_table_names())

    with target_engine.begin() as conn:
        if "students" in tables:
            existing_cols = {c["name"] for c in inspector.get_columns("students")}
            student_alters = {
                "username": "ALTER TABLE students ADD COLUMN username VARCHAR(80)",
                "password_hash": "ALTER TABLE students ADD COLUMN password_hash VARCHAR(256)",
                "reset_token": "ALTER TABLE students ADD COLUMN reset_token VARCHAR(120)",
                "reset_expires_at": "ALTER TABLE students ADD COLUMN reset_expires_at DATETIME",
                "is_active": "ALTER TABLE students ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT 1",
            }
            for col, ddl in student_alters.items():
                if col not in existing_cols:
                    conn.execute(text(ddl))

            # Clean empty-string email values in legacy rows to NULL so unique email index works cleanly
            conn.execute(text("UPDATE students SET email = NULL WHERE email = ''"))
            conn.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS ix_students_username ON students (username)"))
            conn.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS ix_students_email ON students (email)"))

        if "theory_lessons" in tables:
            existing_cols = {c["name"] for c in inspector.get_columns("theory_lessons")}
            lesson_alters = {
                "how_it_works": "ALTER TABLE theory_lessons ADD COLUMN how_it_works TEXT NOT NULL DEFAULT ''",
                "subtopics": "ALTER TABLE theory_lessons ADD COLUMN subtopics JSON NOT NULL DEFAULT '[]'",
                "types_classifications": "ALTER TABLE theory_lessons ADD COLUMN types_classifications JSON NOT NULL DEFAULT '[]'",
                "line_by_line": "ALTER TABLE theory_lessons ADD COLUMN line_by_line JSON NOT NULL DEFAULT '[]'",
                "intermediate_examples": "ALTER TABLE theory_lessons ADD COLUMN intermediate_examples JSON NOT NULL DEFAULT '[]'",
                "advanced_examples": "ALTER TABLE theory_lessons ADD COLUMN advanced_examples JSON NOT NULL DEFAULT '[]'",
                "syntax_runtime_errors": "ALTER TABLE theory_lessons ADD COLUMN syntax_runtime_errors JSON NOT NULL DEFAULT '[]'",
                "interview_questions": "ALTER TABLE theory_lessons ADD COLUMN interview_questions JSON NOT NULL DEFAULT '[]'",
            }
            for col, ddl in lesson_alters.items():
                if col not in existing_cols:
                    conn.execute(text(ddl))
