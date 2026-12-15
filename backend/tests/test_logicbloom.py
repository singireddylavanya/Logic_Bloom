import asyncio
import os
import tempfile
import httpx
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.database.migrations import ensure_schema_migrations
from app.database.session import Base, get_db
from app.main import app
from app.models.models import Problem, TestCase as ProblemTestCase
from app.seed.seed_db import EXPECTED_DISTRIBUTION, collect_all_questions, validate_question_bank
from app.services.ai_mentor_service import AIMentorError, AIMentorService, contains_python_code_leak


@pytest.fixture(scope="module")
def test_env():
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False}, future=True)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
    Base.metadata.create_all(bind=engine)
    ensure_schema_migrations(engine)

    import app.seed.seed_db as seed_mod
    orig_engine = seed_mod.engine
    orig_session = seed_mod.SessionLocal
    seed_mod.engine = engine
    seed_mod.SessionLocal = TestingSessionLocal
    try:
        seed_mod.init_and_seed()
    finally:
        seed_mod.engine = orig_engine
        seed_mod.SessionLocal = orig_session

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestingSessionLocal
    app.dependency_overrides.clear()
    engine.dispose()
    if os.path.exists(db_path):
        os.remove(db_path)


def _req(method: str, url: str, token: str = None, json_body: dict = None):
    async def _do():
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            return await client.request(method, url, headers=headers, json=json_body)

    return asyncio.run(_do())


def test_question_bank_exact_455_and_distribution():
    questions = collect_all_questions()
    ok, report = validate_question_bank(questions)
    assert ok is True
    assert len(questions) == 455
    assert report == EXPECTED_DISTRIBUTION


def test_health_and_private_endpoints_require_auth(test_env):
    r = _req("GET", "/api/health")
    assert r.status_code == 200
    data = r.json()
    assert data["database_connected"] is True
    assert data["topics_count"] == 10
    assert data["problems_count"] == 455
    assert isinstance(data["sandbox_configured"], bool)

    # Unauthenticated private endpoints must return 401
    for method, path in [
        ("GET", "/api/profile"),
        ("GET", "/api/topics"),
        ("GET", "/api/progress"),
        ("GET", "/api/results"),
        ("POST", "/api/execute"),
        ("POST", "/api/ai/hint"),
    ]:
        res = _req(method, path)
        assert res.status_code == 401, f"Expected 401 for {method} {path}, got {res.status_code}"


def test_auth_signup_login_logout_and_user_isolation(test_env):
    # User A signs up
    signup_a = _req(
        "POST",
        "/api/auth/signup",
        json_body={
            "full_name": "Alice Coder",
            "email": "alice@logicbloom.test",
            "password": "Password123!",
            "confirm_password": "Password123!",
        },
    )
    assert signup_a.status_code == 201
    token_a = signup_a.json()["token"]
    assert signup_a.json()["user"]["name"] == "Alice Coder"

    # Duplicate email rejected
    dup = _req(
        "POST",
        "/api/auth/signup",
        json_body={
            "full_name": "Alice Two",
            "email": "alice@logicbloom.test",
            "password": "Password123!",
            "confirm_password": "Password123!",
        },
    )
    assert dup.status_code == 409

    # User A completes lesson 1 and updates goal
    lessons = _req("GET", "/api/topics/python-fundamentals/lessons", token=token_a).json()
    assert len(lessons) >= 1
    assert lessons[0]["how_it_works"] != ""
    assert len(lessons[0]["subtopics"]) >= 1
    assert len(lessons[0]["types_classifications"]) >= 1
    assert len(lessons[0]["line_by_line"]) >= 1
    assert len(lessons[0]["intermediate_examples"]) >= 1
    assert len(lessons[0]["advanced_examples"]) >= 1
    assert len(lessons[0]["syntax_runtime_errors"]) >= 1
    assert len(lessons[0]["interview_questions"]) >= 1

    comp = _req("POST", f"/api/lessons/{lessons[0]['id']}/complete", token=token_a, json_body={"quiz_score": 100})
    assert comp.status_code == 200

    prog_a = _req("GET", "/api/progress", token=token_a).json()
    assert prog_a["completed_lessons"] == 1

    # User B signs up -> completely isolated 0% progress
    signup_b = _req(
        "POST",
        "/api/auth/signup",
        json_body={
            "full_name": "Bob Learner",
            "email": "bob@logicbloom.test",
            "password": "BobPassword1!",
            "confirm_password": "BobPassword1!",
        },
    )
    assert signup_b.status_code == 201
    token_b = signup_b.json()["token"]

    prog_b = _req("GET", "/api/progress", token=token_b).json()
    assert prog_b["completed_lessons"] == 0
    assert prog_b["solved_questions"] == 0

    prof_b = _req("GET", "/api/profile", token=token_b).json()
    assert prof_b["name"] == "Bob Learner"
    assert prof_b["email"] == "bob@logicbloom.test"

    # Profile duplicate email must return clean 409 rather than 500 IntegrityError
    clash_email = _req(
        "PUT",
        "/api/profile",
        token=token_b,
        json_body={"email": "alice@logicbloom.test"},
    )
    assert clash_email.status_code == 409

    # Logout invalidates token_b
    out = _req("POST", "/api/auth/logout", token=token_b)
    assert out.status_code == 200
    assert _req("GET", "/api/auth/me", token=token_b).status_code == 401

    # Login restores access
    login_b = _req(
        "POST",
        "/api/auth/login",
        json_body={"identifier": "bob@logicbloom.test", "password": "BobPassword1!", "remember_me": True},
    )
    assert login_b.status_code == 200
    assert login_b.json()["remember_me"] is True
    assert _req("GET", "/api/auth/me", token=login_b.json()["token"]).status_code == 200


def test_topic_specific_practice_and_hidden_cases(test_env):
    login = _req(
        "POST",
        "/api/auth/login",
        json_body={"identifier": "alice@logicbloom.test", "password": "Password123!"},
    )
    token = login.json()["token"]

    pf = _req("GET", "/api/topics/python-fundamentals/problems", token=token).json()
    assert len(pf) == 30
    assert all(p["topic_slug"] == "python-fundamentals" for p in pf)

    lp_inter = _req("GET", "/api/topics/loops-and-patterns/problems?difficulty=Intermediate", token=token).json()
    assert len(lp_inter) == 20
    assert all(p["topic_slug"] == "loops-and-patterns" and p["difficulty"] == "Intermediate" for p in lp_inter)

    SessionLocal = test_env
    db = SessionLocal()
    first_prob = db.query(Problem).order_by(Problem.id.asc()).first()
    hidden_count = db.query(ProblemTestCase).filter(ProblemTestCase.problem_id == first_prob.id, ProblemTestCase.is_hidden == True).count()
    db.close()

    detail = _req("GET", f"/api/problems/{first_prob.id}", token=token).json()
    assert detail["hidden_test_count"] == hidden_count
    assert len(detail["public_test_cases"]) >= 2
    assert '"is_hidden": True' not in str(detail)


def test_sandbox_disabled_blocks_unsafe_execution(test_env, monkeypatch):
    token = _req(
        "POST",
        "/api/auth/login",
        json_body={"identifier": "alice@logicbloom.test", "password": "Password123!"},
    ).json()["token"]

    settings = get_settings()
    orig_mode = settings.SANDBOX_MODE
    monkeypatch.setattr(settings, "SANDBOX_MODE", "disabled")

    assert _req("POST", "/api/execute", token=token, json_body={"code": "print(1)", "custom_input": ""}).status_code == 503
    assert _req("POST", "/api/run-tests", token=token, json_body={"problem_id": 1, "code": "print(1)"}).status_code == 503
    assert _req("POST", "/api/submit", token=token, json_body={"problem_id": 1, "code": "print(1)"}).status_code == 503

    monkeypatch.setattr(settings, "SANDBOX_MODE", orig_mode)


def test_docker_sandbox_live_execution_when_configured(test_env):
    health = _req("GET", "/api/health").json()
    if not health["sandbox_configured"]:
        pytest.skip("Docker sandbox is not configured/running on this host.")

    token = _req(
        "POST",
        "/api/auth/login",
        json_body={"identifier": "alice@logicbloom.test", "password": "Password123!"},
    ).json()["token"]

    res = _req(
        "POST",
        "/api/execute",
        token=token,
        json_body={
            "code": "a = 10\nd = 20\ns = 30\nw = 40\nprint(a, d, s, w)",
            "custom_input": "",
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["sandbox_configured"] is True
    assert body["status"] == "Success"
    assert body["stdout"].strip() == "10 20 30 40"


def test_ai_mentor_unconfigured_error_and_three_hint_guardrails(test_env, monkeypatch):
    token = _req(
        "POST",
        "/api/auth/login",
        json_body={"identifier": "alice@logicbloom.test", "password": "Password123!"},
    ).json()["token"]

    # Unconfigured returns ai_configured=False
    r = _req("POST", "/api/ai/hint", token=token, json_body={"problem_id": 1, "code": ""})
    assert r.status_code == 200
    assert r.json()["ai_configured"] is False

    settings = get_settings()
    monkeypatch.setattr(settings, "AI_API_KEY", "test-key-for-mock")

    # Provider error surfaces cleanly (e.g. 429 rate limit)
    async def rate_limited_llm(system_prompt: str, user_prompt: str) -> str:
        raise AIMentorError("AI provider rate limit exceeded", status_code=429)

    monkeypatch.setattr(AIMentorService, "_call_llm", staticmethod(rate_limited_llm))
    err_res = _req("POST", "/api/ai/understand", token=token, json_body={"problem_id": 1, "code": ""})
    assert err_res.status_code == 429
    assert "rate limit" in err_res.json()["detail"].lower()

    # Valid mocked LLM for 3-hint progression
    async def fake_llm(system_prompt: str, user_prompt: str) -> str:
        if "Complete Solution" in user_prompt:
            return '{"problem_understanding":"Sum two numbers","approach":"Split and add","step_by_step_logic":["Read","Add"],"pseudocode":"read a, b; print a+b","relevant_concepts":["int"],"complete_python_code":"a,b=map(int,input().split())\\nprint(a+b)","line_by_line_explanation":["Reads and prints sum"],"sample_execution":"12 8 -> 20","complexity":{"time":"O(1)","space":"O(1)"}}'
        return "Focus on splitting the input line and converting tokens to integers. What built-in converts text to int?"

    monkeypatch.setattr(AIMentorService, "_call_llm", staticmethod(fake_llm))

    # Solution locked before 3 hints
    assert _req("POST", "/api/ai/solution", token=token, json_body={"problem_id": 1, "code": ""}).status_code == 403

    for expected_hint in (1, 2, 3):
        h = _req("POST", "/api/ai/hint", token=token, json_body={"problem_id": 1, "code": ""}).json()
        assert h["hints_used"] == expected_hint
        assert h["solution_unlocked"] is False

    h4 = _req("POST", "/api/ai/hint", token=token, json_body={"problem_id": 1, "code": ""}).json()
    assert h4["hints_used"] == 3
    assert h4["solution_unlocked"] is False

    sol = _req("POST", "/api/ai/solution", token=token, json_body={"problem_id": 1, "code": ""})
    assert sol.status_code == 200
    assert sol.json()["solution_unlocked"] is True
    assert sol.json()["structured"]["complete_python_code"] != ""

    assert contains_python_code_leak("```python\nprint(1)\n```") is True
    assert contains_python_code_leak("Break the task into reading and summing.") is False

    rst = _req("POST", "/api/ai/reset/1", token=token).json()
    assert rst["hints_used"] == 0
    assert rst["solution_unlocked"] is False
