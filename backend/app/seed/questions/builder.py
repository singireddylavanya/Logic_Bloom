import re
from typing import List, Tuple


def _slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s


def make_q(
    code: str,
    topic_slug: str,
    difficulty: str,
    title: str,
    description: str,
    input_format: str,
    output_format: str,
    constraints: str,
    sample_explanation: str,
    concepts: List[str],
    public_cases: List[Tuple[str, str]],
    hidden_cases: List[Tuple[str, str]],
    starter_code: str = None,
) -> dict:
    """Create a validated question dictionary with all 15 required fields."""
    assert difficulty in ("Basic", "Intermediate", "Advanced"), f"Bad difficulty: {difficulty}"
    assert len(public_cases) >= 2, f"{code}: need >= 2 public cases"
    assert len(hidden_cases) >= 2, f"{code}: need >= 2 hidden cases"

    sample_in, sample_out = public_cases[0]
    default_starter = (
        f"# {code}: {title}\n"
        f"# Read input from stdin and print the result to stdout.\n\n"
        f"def solve():\n"
        f"    # Write your logic here\n"
        f"    pass\n\n\n"
        f"if __name__ == '__main__':\n"
        f"    solve()\n"
    )
    return {
        "question_code": code,
        "slug": f"{code.lower()}-{_slugify(title)}",
        "topic_slug": topic_slug,
        "difficulty": difficulty,
        "title": title,
        "description": description,
        "input_format": input_format,
        "output_format": output_format,
        "constraints": constraints,
        "sample_input": sample_in,
        "sample_output": sample_out,
        "sample_explanation": sample_explanation,
        "starter_code": starter_code or default_starter,
        "related_concepts": concepts,
        "public_test_cases": [
            {"input_data": inp, "expected_output": out, "is_hidden": False}
            for inp, out in public_cases
        ],
        "hidden_test_cases": [
            {"input_data": inp, "expected_output": out, "is_hidden": True}
            for inp, out in hidden_cases
        ],
    }
