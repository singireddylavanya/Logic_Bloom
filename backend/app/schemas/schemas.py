from datetime import datetime, date
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    app_name: str
    database_connected: bool
    topics_count: int
    problems_count: int
    ai_configured: bool
    ai_provider: str
    sandbox_configured: bool
    sandbox_mode: str
    sandbox_message: str


class SignUpIn(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: str = Field(..., min_length=5, max_length=200)
    password: str = Field(..., min_length=6, max_length=128)
    confirm_password: str = Field(..., min_length=6, max_length=128)


class LoginIn(BaseModel):
    identifier: str = Field(..., min_length=2, max_length=200)
    password: str = Field(..., min_length=1, max_length=128)
    remember_me: bool = False


class ForgotPasswordIn(BaseModel):
    identifier: str = Field(..., min_length=2, max_length=200)


class ResetPasswordIn(BaseModel):
    identifier: str = Field(..., min_length=2, max_length=200)
    reset_token: str = Field(..., min_length=6, max_length=120)
    new_password: str = Field(..., min_length=6, max_length=128)
    confirm_password: str = Field(..., min_length=6, max_length=128)


class AuthUserOut(BaseModel):
    id: int
    name: str
    username: Optional[str] = None
    email: Optional[str] = None
    current_topic_id: Optional[int] = None


class AuthSessionOut(BaseModel):
    token: str
    remember_me: bool
    user: AuthUserOut


class StudentProfileOut(BaseModel):
    id: int
    name: str
    username: Optional[str] = None
    email: Optional[str] = None
    bio: Optional[str] = None
    goal_title: str
    goal_target_date: str
    daily_target_problems: int
    preferred_editor_font_size: int
    preferred_difficulty: str
    current_topic_id: Optional[int] = None
    current_topic_slug: Optional[str] = None
    current_topic_title: Optional[str] = None
    stats: Dict[str, Any] = Field(default_factory=dict)


class StudentProfileUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    email: Optional[str] = Field(default=None, max_length=200)
    bio: Optional[str] = Field(default=None, max_length=300)
    goal_title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    goal_target_date: Optional[str] = Field(default=None, max_length=30)
    daily_target_problems: Optional[int] = Field(default=None, ge=1, le=50)
    preferred_editor_font_size: Optional[int] = Field(default=None, ge=11, le=24)
    preferred_difficulty: Optional[Literal["Basic", "Intermediate", "Advanced"]] = None
    current_topic_id: Optional[int] = None


class TopicSummaryOut(BaseModel):
    id: int
    slug: str
    title: str
    short_title: str
    order_index: int
    level: str
    description: str
    icon_name: str
    estimated_hours: int
    total_problems: int
    solved_problems: int
    attempted_problems: int
    total_lessons: int
    completed_lessons: int
    is_completed: bool
    is_current: bool
    difficulty_counts: Dict[str, int]


class TheoryLessonOut(BaseModel):
    id: int
    topic_id: int
    order_index: int
    title: str
    subtitle: str
    level: str
    introduction: str
    definition: str
    why_used: List[str]
    where_used: List[str]
    how_it_works: str = ""
    subtopics: List[Dict[str, Any]] = Field(default_factory=list)
    types_classifications: List[Dict[str, Any]] = Field(default_factory=list)
    syntax: str
    line_by_line: List[Dict[str, Any]] = Field(default_factory=list)
    examples: List[Dict[str, Any]]
    intermediate_examples: List[Dict[str, Any]] = Field(default_factory=list)
    advanced_examples: List[Dict[str, Any]] = Field(default_factory=list)
    step_by_step: List[Dict[str, Any]]
    dry_run: List[Dict[str, Any]]
    expected_output: str
    common_mistakes: List[Dict[str, Any]]
    syntax_runtime_errors: List[Dict[str, Any]] = Field(default_factory=list)
    comparisons: List[Dict[str, Any]]
    real_world_apps: List[Dict[str, Any]]
    interview_questions: List[Dict[str, Any]] = Field(default_factory=list)
    knowledge_check: List[Dict[str, Any]]
    is_completed: bool = False
    quiz_score: Optional[int] = None


class LessonCompleteIn(BaseModel):
    quiz_score: Optional[int] = Field(default=None, ge=0, le=100)


class PublicTestCaseOut(BaseModel):
    id: int
    order_index: int
    input_data: str
    expected_output: str
    explanation: Optional[str] = None


class ProblemSummaryOut(BaseModel):
    id: int
    question_code: str
    slug: str
    topic_id: int
    topic_slug: str
    topic_title: str
    order_in_topic: int
    title: str
    difficulty: Literal["Basic", "Intermediate", "Advanced"]
    related_concepts: List[str]
    solved: bool = False
    attempted: bool = False
    last_verdict: Optional[str] = None


class ProblemDetailOut(BaseModel):
    id: int
    question_code: str
    slug: str
    topic_id: int
    topic_slug: str
    topic_title: str
    order_in_topic: int
    total_in_topic: int
    prev_problem_id: Optional[int] = None
    next_problem_id: Optional[int] = None
    title: str
    difficulty: Literal["Basic", "Intermediate", "Advanced"]
    description: str
    input_format: str
    output_format: str
    constraints: str
    sample_input: str
    sample_output: str
    sample_explanation: str
    starter_code: str
    related_concepts: List[str]
    public_test_cases: List[PublicTestCaseOut]
    hidden_test_count: int
    solved: bool = False


class ExecuteCustomIn(BaseModel):
    problem_id: Optional[int] = None
    code: str = Field(..., min_length=1, max_length=50000)
    custom_input: str = Field(default="", max_length=20000)


class RunTestsIn(BaseModel):
    problem_id: int
    code: str = Field(..., min_length=1, max_length=50000)


class SubmitCodeIn(BaseModel):
    problem_id: int
    code: str = Field(..., min_length=1, max_length=50000)


class TestCaseResultOut(BaseModel):
    case_number: int
    is_hidden: bool
    passed: bool
    status: str
    execution_time_ms: float
    input_data: Optional[str] = None
    expected_output: Optional[str] = None
    actual_output: Optional[str] = None
    error: Optional[str] = None


class ExecutionResultOut(BaseModel):
    sandbox_configured: bool
    sandbox_mode: str
    status: str
    stdout: str = ""
    stderr: str = ""
    execution_time_ms: float = 0.0
    message: Optional[str] = None


class EvaluationResultOut(BaseModel):
    sandbox_configured: bool
    sandbox_mode: str
    verdict: str
    passed_cases: int
    total_cases: int
    execution_time_ms: float
    submission_id: Optional[int] = None
    results: List[TestCaseResultOut] = Field(default_factory=list)
    message: Optional[str] = None


class SubmissionOut(BaseModel):
    id: int
    problem_id: int
    question_code: str
    problem_title: str
    topic_id: int
    topic_title: str
    difficulty: str
    verdict: str
    passed_cases: int
    total_cases: int
    execution_time_ms: float
    output_summary: Optional[str] = None
    created_at: datetime


class AIRequestIn(BaseModel):
    problem_id: int
    code: str = Field(default="", max_length=50000)
    error_output: Optional[str] = Field(default="", max_length=20000)
    failed_cases_summary: Optional[str] = Field(default="", max_length=20000)
    question: Optional[str] = Field(default="", max_length=4000)


class AIMentorResponseOut(BaseModel):
    ai_configured: bool
    action: str
    hints_used: int
    solution_unlocked: bool
    message: str
    structured: Optional[Dict[str, Any]] = None
    blocked_code_leak: bool = False


class AIHistoryOut(BaseModel):
    ai_configured: bool
    ai_provider: str
    ai_model: str
    problem_id: int
    hints_used: int
    solution_unlocked: bool
    hint_1: Optional[str] = None
    hint_2: Optional[str] = None
    hint_3: Optional[str] = None
    solution_data: Optional[Dict[str, Any]] = None
    chat_messages: List[Dict[str, Any]] = Field(default_factory=list)


class AIStatusOut(BaseModel):
    ai_enabled: bool
    ai_configured: bool
    ai_provider: str
    ai_model: str
    primary_configured: bool
    fallback_enabled: bool
    fallback_provider: str
    fallback_configured: bool
    ollama_reachable: Optional[bool] = None
    status: str
    message: str
