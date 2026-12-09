from pathlib import Path


ESSAY = Path(__file__).resolve().parents[3] / "docs" / "workflow-principles.md"


def _principle_paragraphs(number):
    essay = ESSAY.read_text(encoding="utf-8")
    _, start, rest = essay.partition(f"\n### {number}. ")
    section, end, _ = rest.partition(f"\n### {number + 1}. ")
    assert start and end, f"could not locate principle {number}"
    _, _, body = section.partition("\n")
    return [" ".join(paragraph.split()) for paragraph in body.strip().split("\n\n")]


def _principle_one_paragraphs():
    return _principle_paragraphs(1)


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
    assert "preserves their meaning under principle 7." in handoff
    assert "The independent verification in principle 10 gives the verdict." in handoff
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


def test_c3_calvin_cap_stops_for_independent_scope_assessment_and_breakdown():
    principle = " ".join(_principle_paragraphs(11))
    assert "Whatever is still open after the third cycle goes to a human" not in principle
    assert (
        "A clarity check asks about ambiguities, hidden assumptions and missing decisions "
        "in the criteria."
    ) in principle
    assert "A third clarity check or review cycle with a blocker stops the loop for assessment." in principle
    assert (
        "The conductor, the agent coordinating the work item, calls an assessor who did not "
        "author the work that failed the check."
    ) in principle
    assert (
        "When a clarity check caps, the assessor examines the task's scope and proposes one permitted "
        "breakdown when the task has separable responsibilities."
    ) in principle
    assert "The resulting work has its own independent proof and review." in principle


def test_c4_review_or_qa_cap_applies_one_operation_after_invariants_pass():
    principle = " ".join(_principle_paragraphs(11))
    assert "If the checks still fail after the third cycle, a human decides." not in principle
    assert "A third clarity check or review cycle with a blocker stops the loop for assessment." in principle
    assert "A third fix cycle followed by a failed check stops the loop for assessment." in principle
    assert (
        "At a pre-code review cap or a post-code review or QA cap, the assessor examines "
        "scope, design and approach."
    ) in principle
    assert (
        "When the assessor proposes a permitted operation, the workflow applies that one "
        "operation autonomously once its invariants pass."
    ) in principle
    assert "A failed invariant keeps the work stopped and is named in the outcome." in principle
    assert (
        "An assessment that finds no permitted operation records that outcome and leaves the task stopped."
    ) in principle
    assert "The resulting work has its own independent proof and review." in principle


def test_c5_repeat_cap_gets_a_new_independent_assessment_at_the_parent_level():
    principle = " ".join(_principle_paragraphs(11))
    assert (
        "When a task with a parent reaches another cap under the same record after the first "
        "assessment's operation was applied, the agent acting for the parent task obtains a "
        "new independent assessment at the parent level and gives the assessor the prior cap record."
    ) in principle


def test_c6_cap_assessment_waits_for_an_owner_reserved_decision():
    principle = " ".join(_principle_paragraphs(13))
    assert "a check still failing after the third fix cycle" not in principle
    assert "A stop also has to reach someone." not in principle
    assert "A capped check stops for the assessment in principle 11." in principle
    assert (
        "The project's stated constraints identify the decisions reserved for the owner, "
        "including which hard-to-reverse choices need their approval."
    ) in principle
    assert (
        "When the assessment raises a reserved decision, the conductor sends the assessment "
        "and its outcome to the owner and waits for "
        "the owner's decision before the workflow acts on it."
    ) in principle
    assert (
        "A merge conflict and a criterion nobody can state as an observable outcome are "
        "irreducible stops."
    ) in principle
    assert "A stop that needs human judgment has to reach the person who can decide." in principle


def test_c7_parentless_root_repeat_cap_gets_an_independent_full_redesign_assessment():
    principle = " ".join(_principle_paragraphs(11))
    assert (
        "When a root with no parent reaches another cap under the same task record, the "
        "conductor commissions an independent assessment for a full redesign and gives "
        "the assessor that root's prior cap record. If that assessment proposes a permitted "
        "operation and its invariants pass, the workflow applies exactly that one operation."
    ) in principle
    assert "At any cap, a decision reserved for the owner follows principle 13." in principle
    assert (
        "Each assessment and the resulting work count against the same budget under principle 13. "
        "Once the budget is spent, the run ends."
    ) in principle
