from pathlib import Path


ESSAY = Path(__file__).resolve().parents[3] / "docs" / "workflow-principles.md"


def _principle_one_paragraphs():
    essay = ESSAY.read_text(encoding="utf-8")
    _, start, rest = essay.partition("\n### 1. ")
    section, end, _ = rest.partition("\n### 2. ")
    assert start and end, "could not locate principle 1"
    _, _, body = section.partition("\n")
    return [" ".join(paragraph.split()) for paragraph in body.strip().split("\n\n")]


def test_c1_same_agent_handoff_carries_acceptance_cases_and_verdict():
    paragraphs = _principle_one_paragraphs()
    old_handoff = "the plan still reaches the executor as its own hand-off"
    assert all(old_handoff not in paragraph for paragraph in paragraphs), (
        "principle 1 retains the old unconditional hand-off"
    )
    condition = "When the same agent plans and executes,"
    handoff = next(
        (paragraph for paragraph in paragraphs if paragraph.startswith(condition)),
        "",
    )
    assert handoff, "principle 1 has no hand-off for one agent planning and executing"
    assert f"{condition} the task contract carries the hand-off." in handoff
    assert "The parent writes the acceptance cases in the definition of done." in handoff
    assert "The executor turns those cases into test code that preserves their meaning" in handoff
    assert "the independent check under principle 7 gives the verdict" in handoff
    assert (
        "A missing acceptance case pauses dispatch until the parent supplies it. "
        "Only then can the executor accept the hand-off."
    ) in handoff


def test_c2_different_agents_handoff_the_plan_separately():
    handoff = (
        "When different agents plan and execute, "
        "the executor receives the plan as a separate hand-off."
    )
    assert any(handoff in paragraph for paragraph in _principle_one_paragraphs())
