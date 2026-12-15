import json
import re
import time
from collections import deque
from datetime import datetime
from typing import Any, Deque, Dict, List, Optional, Tuple
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.models import HintHistory, LearningActivity, Problem, Student
from app.services.ai_providers import (
    AIProviderError,
    AIProviderManager,
    UNCONFIGURED_MESSAGE,
)


_CODE_FENCE_RE = re.compile(r"```[\s\S]*?```", re.MULTILINE)
_PY_BLOCK_RE = re.compile(
    r"(?:^|\n)\s*(?:def\s+\w+\s*\(|class\s+\w+|for\s+\w+\s+in\s+|while\s+.+?:|if\s+.+?:[\s\S]*?\n\s+return\b|import\s+\w+|from\s+\w+\s+import)",
    re.MULTILINE,
)


def contains_python_code_leak(text: str) -> bool:
    """Detect whether an LLM response leaks Python code blocks or multi-line solutions."""
    if not text:
        return False
    if _CODE_FENCE_RE.search(text):
        return True
    lines = [ln for ln in text.splitlines() if ln.strip()]
    code_like_lines = sum(
        1
        for ln in lines
        if re.match(
            r"^\s*(def |class |for |while |elif |else:|try:|except |return |print\(|input\(|import |from )",
            ln,
        )
    )
    if code_like_lines >= 2:
        return True
    if _PY_BLOCK_RE.search(text) and code_like_lines >= 1:
        return True
    return False


def sanitize_code_leak(text: str) -> str:
    """Strip fenced or multi-line Python code if regeneration still leaked code."""
    cleaned = _CODE_FENCE_RE.sub(
        "[Code block withheld to protect your independent problem-solving flow — focus on the conceptual steps above.]",
        text,
    )
    safe_lines = []
    for line in cleaned.splitlines():
        if re.match(r"^\s*(def |class |import |from )", line):
            continue
        safe_lines.append(line)
    return "\n".join(safe_lines).strip()


class AIMentorError(AIProviderError):
    """Structured error surfaced cleanly to the client for AI provider issues."""
    pass


_STUDENT_RATE_BUCKETS: Dict[int, Deque[float]] = {}


def _enforce_student_rate_limit(student_id: int, limit_per_minute: int) -> None:
    if limit_per_minute <= 0:
        return
    now = time.monotonic()
    bucket = _STUDENT_RATE_BUCKETS.setdefault(student_id, deque())
    while bucket and (now - bucket[0]) > 60.0:
        bucket.popleft()
    if len(bucket) >= limit_per_minute:
        raise AIMentorError(
            "Too many AI Mentor requests in one minute. Please pause briefly and try again.",
            status_code=429,
            error_type="rate_limited",
        )
    bucket.append(now)


class AIMentorService:
    """Backend-enforced Socratic AI Mentor service.

    Never fabricates AI responses when AI_API_KEY is not configured.
    Enforces the 3-hint progression and code-leakage rules server-side.
    """

    @staticmethod
    def get_or_create_history(db: Session, student_id: int, problem_id: int) -> HintHistory:
        history = (
            db.query(HintHistory)
            .filter(HintHistory.student_id == student_id, HintHistory.problem_id == problem_id)
            .first()
        )
        if not history:
            history = HintHistory(
                student_id=student_id,
                problem_id=problem_id,
                hints_used=0,
                solution_unlocked=False,
                chat_messages=[],
            )
            db.add(history)
            db.commit()
            db.refresh(history)
        return history

    @staticmethod
    def _build_problem_context(problem: Problem, student_code: str) -> str:
        return (
            f"Problem Code: {problem.question_code}\n"
            f"Title: {problem.title}\n"
            f"Topic: {problem.topic.title if problem.topic else 'Python'}\n"
            f"Difficulty: {problem.difficulty}\n"
            f"Description: {problem.description}\n"
            f"Input Format: {problem.input_format}\n"
            f"Output Format: {problem.output_format}\n"
            f"Constraints: {problem.constraints}\n"
            f"Sample Input:\n{problem.sample_input}\n"
            f"Sample Output:\n{problem.sample_output}\n"
            f"Related Concepts: {', '.join(problem.related_concepts or [])}\n\n"
            f"Student's Current Editor Code:\n```python\n{student_code or '# (empty editor)'}\n```"
        )

    @staticmethod
    async def _call_llm(system_prompt: str, user_prompt: str) -> str:
        settings = get_settings()
        try:
            text, _ = await AIProviderManager.generate(system_prompt, user_prompt, settings)
            return text
        except AIProviderError as exc:
            raise AIMentorError(exc.message, status_code=exc.status_code, error_type=exc.error_type)

    @classmethod
    async def _call_no_code_mentor(cls, system_prompt: str, user_prompt: str) -> Tuple[str, bool]:
        """Calls LLM and validates that no Python solution code is leaked."""
        text = await cls._call_llm(system_prompt, user_prompt)
        if not contains_python_code_leak(text):
            return text, False

        # One strict regeneration attempt
        regen_prompt = (
            user_prompt
            + "\n\nCRITICAL CORRECTION: Your previous draft contained Python code syntax or code blocks. "
            "Rewrite it using ONLY plain English concepts, logic questions, and high-level steps with ZERO Python code or fenced code blocks."
        )
        text_retry = await cls._call_llm(system_prompt, regen_prompt)
        if not contains_python_code_leak(text_retry):
            return text_retry, True

        return sanitize_code_leak(text_retry), True

    @classmethod
    def _record_message(
        cls,
        db: Session,
        history: HintHistory,
        action: str,
        user_summary: str,
        mentor_reply: str,
        structured: Optional[Dict[str, Any]] = None,
    ) -> None:
        messages = list(history.chat_messages or [])
        now_iso = datetime.utcnow().isoformat()
        messages.append(
            {
                "role": "student",
                "action": action,
                "content": user_summary,
                "timestamp": now_iso,
            }
        )
        messages.append(
            {
                "role": "mentor",
                "action": action,
                "content": mentor_reply,
                "structured": structured,
                "timestamp": now_iso,
            }
        )
        history.chat_messages = messages[-40:]
        history.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(history)

    @classmethod
    async def run_action(
        cls,
        db: Session,
        student: Student,
        problem: Problem,
        action: str,
        code: str,
        error_output: str = "",
        failed_cases_summary: str = "",
        question: str = "",
    ) -> Dict[str, Any]:
        settings = get_settings()
        history = cls.get_or_create_history(db, student.id, problem.id)

        if not settings.AI_ENABLED:
            return {
                "ai_configured": False,
                "action": action,
                "hints_used": history.hints_used,
                "solution_unlocked": history.solution_unlocked,
                "message": "AI Mentor is currently disabled in backend configuration (AI_ENABLED=false).",
                "structured": None,
                "blocked_code_leak": False,
            }

        if not settings.ai_configured:
            return {
                "ai_configured": False,
                "action": action,
                "hints_used": history.hints_used,
                "solution_unlocked": history.solution_unlocked,
                "message": UNCONFIGURED_MESSAGE,
                "structured": None,
                "blocked_code_leak": False,
            }

        _enforce_student_rate_limit(student.id, settings.AI_RATE_LIMIT_PER_MINUTE)

        ctx = cls._build_problem_context(problem, code)
        base_system = (
            "You are LogicBloom AI Mentor, a patient, encouraging senior Python educator. "
            "Your core philosophy is: 'Teach students HOW TO THINK and HOW TO WRITE CODE, instead of directly giving them code.' "
            "Refer directly to the student's current code when relevant, ask guiding questions, and explain concepts in beginner-friendly language."
        )

        # Enforce strict 3-hint limit and unlock rules
        if action == "hint":
            if history.hints_used >= 3:
                return {
                    "ai_configured": True,
                    "action": "hint",
                    "hints_used": history.hints_used,
                    "solution_unlocked": history.solution_unlocked,
                    "message": (
                        "You have already used all 3 hints for this problem. "
                        "If you still feel stuck, click 'Show Complete Solution' to review the full step-by-step solution."
                    ),
                    "structured": {"hint_number": 3, "limit_reached": True},
                    "blocked_code_leak": False,
                }

            next_hint = history.hints_used + 1
            previous_hints = "\n".join(
                f"- Hint {i}: {getattr(history, f'hint_{i}')}"
                for i in range(1, next_hint)
                if getattr(history, f"hint_{i}")
            )
            hint_rules = {
                1: (
                    "Generate HINT 1 (Conceptual Clue): Give a small conceptual clue to help the student understand where to start. "
                    "Do NOT give the full algorithm. Do NOT include ANY Python code or syntax."
                ),
                2: (
                    "Generate HINT 2 (Next Logical Step): Give a stronger clue explaining the next logical step and ask the student "
                    "to think about the required operations or edge cases. Do NOT repeat Hint 1. Do NOT provide complete code or Python snippets."
                ),
                3: (
                    "Generate HINT 3 (Detailed Direction): Give a detailed logical direction or plain-English step-by-step plan (pseudocode concepts only, NO Python code). "
                    "Help the student connect the full logic without writing a Python program."
                ),
            }[next_hint]

            prompt = (
                f"{ctx}\n\nPrevious Hints Already Given:\n{previous_hints or 'None'}\n\n"
                f"Task: {hint_rules}\nKeep your answer concise, clear, and end with one guiding question."
            )
            reply, blocked = await cls._call_no_code_mentor(base_system, prompt)

            setattr(history, f"hint_{next_hint}", reply)
            history.hints_used = next_hint
            cls._record_message(db, history, "hint", f"Requested Hint {next_hint}/3", reply, {"hint_number": next_hint})
            return {
                "ai_configured": True,
                "action": "hint",
                "hints_used": history.hints_used,
                "solution_unlocked": history.solution_unlocked,
                "message": reply,
                "structured": {"hint_number": next_hint},
                "blocked_code_leak": blocked,
            }

        if action == "solution":
            if history.hints_used < 3:
                return {
                    "ai_configured": True,
                    "action": "solution",
                    "hints_used": history.hints_used,
                    "solution_unlocked": False,
                    "message": (
                        f"Complete Solution is locked until you use all 3 hints ({history.hints_used}/3 used). "
                        "Use 'Get Hint' to build your thinking step by step first."
                    ),
                    "structured": {"locked": True, "required_hints": 3, "hints_used": history.hints_used},
                    "blocked_code_leak": False,
                }

            if history.solution_unlocked and history.solution_data:
                return {
                    "ai_configured": True,
                    "action": "solution",
                    "hints_used": history.hints_used,
                    "solution_unlocked": True,
                    "message": "Here is the complete structured solution for your review.",
                    "structured": history.solution_data,
                    "blocked_code_leak": False,
                }

            solution_prompt = (
                f"{ctx}\n\nThe student has completed all 3 hints and explicitly requested the Complete Solution.\n"
                "Return ONLY valid JSON with these exact 9 keys:\n"
                "{\n"
                '  "problem_understanding": "...",\n'
                '  "approach": "...",\n'
                '  "step_by_step_logic": ["step 1", "step 2"],\n'
                '  "pseudocode": "...",\n'
                '  "relevant_concepts": ["concept 1", "concept 2"],\n'
                '  "complete_python_code": "...",\n'
                '  "line_by_line_explanation": ["line/block explanation 1", "..."],\n'
                '  "sample_execution": "...",\n'
                '  "complexity": {"time": "...", "space": "..."}\n'
                "}\n"
                "Do not wrap the JSON in markdown fences if avoidable; ensure valid JSON."
            )
            raw = await cls._call_llm(base_system, solution_prompt)
            cleaned_json = raw.strip()
            if cleaned_json.startswith("```"):
                cleaned_json = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned_json, flags=re.DOTALL).strip()
            try:
                structured = json.loads(cleaned_json)
            except json.JSONDecodeError:
                structured = {
                    "problem_understanding": raw,
                    "approach": "Structured review",
                    "step_by_step_logic": [],
                    "pseudocode": "",
                    "relevant_concepts": problem.related_concepts or [],
                    "complete_python_code": "",
                    "line_by_line_explanation": [],
                    "sample_execution": "",
                    "complexity": {"time": "N/A", "space": "N/A"},
                }

            history.solution_unlocked = True
            history.solution_data = structured
            cls._record_message(
                db,
                history,
                "solution",
                "Requested Complete Solution (after 3 hints)",
                "Complete solution unlocked and structured below.",
                structured,
            )
            return {
                "ai_configured": True,
                "action": "solution",
                "hints_used": history.hints_used,
                "solution_unlocked": True,
                "message": "Complete solution unlocked.",
                "structured": structured,
                "blocked_code_leak": False,
            }

        # Non-solution mentor actions (strictly no complete Python code)
        action_instructions = {
            "understand": (
                "Explain the problem statement in plain, beginner-friendly words. Break down what the inputs mean, "
                "what output is expected, and walk through the sample example manually. Do NOT give Python code."
            ),
            "theory": (
                "Explain the core Python concepts needed for this problem (from Related Concepts), why they fit here, "
                "and a tiny conceptual takeaway. Do NOT write the solution code."
            ),
            "build-logic": (
                "Help the student design the step-by-step logical thought process (inputs -> transformations -> edge cases -> output) "
                "using plain English and guiding questions. Do NOT provide Python code."
            ),
            "explain-code": (
                "Review the student's current editor code line by line in simple terms, pointing out what each part currently does "
                "and asking if anything seems missing. Do NOT rewrite the full solution in Python."
            ),
            "debug": (
                f"Inspect the student's code and this error/output:\n{error_output or 'No traceback provided.'}\n"
                "Explain WHY the bug happens in simple language and guide the student on what line/concept to fix without writing the full fixed program."
            ),
            "analyze-failures": (
                f"Analyze why the student's code might fail test cases:\n{failed_cases_summary or 'Wrong answer on test cases.'}\n"
                "Point out likely edge cases (empty inputs, boundaries, negative values, formatting) and ask a guiding question. Do NOT give the solution code."
            ),
            "chat": (
                f"Answer the student's question thoughtfully while respecting the rule against giving away complete Python code:\n"
                f"Student question: {question or 'How should I approach this?'}"
            ),
        }

        instruction = action_instructions.get(action, action_instructions["chat"])
        user_prompt = f"{ctx}\n\nMentor Action: {instruction}\nRemember: Never provide complete Python solution code."
        reply, blocked = await cls._call_no_code_mentor(base_system, user_prompt)

        user_label = question if action == "chat" and question else f"Clicked: {action}"
        cls._record_message(db, history, action, user_label, reply)
        return {
            "ai_configured": True,
            "action": action,
            "hints_used": history.hints_used,
            "solution_unlocked": history.solution_unlocked,
            "message": reply,
            "structured": None,
            "blocked_code_leak": blocked,
        }
