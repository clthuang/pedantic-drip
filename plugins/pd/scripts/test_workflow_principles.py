import json
import re
from pathlib import Path

from pd_common import blank_fences


ROOT = Path(__file__).resolve().parents[3]
ESSAY = ROOT / "docs" / "workflow-principles.md"
PACKAGE_README = Path("README.md")
METHOD = Path("references/workflow-method.md")
COMPANION = METHOD.with_name(ESSAY.name)
MARKDOWN_LINK = re.compile(r"(?<!!)\[[^]\n]+\]\(([^)\s]+)\)")
INLINE_CODE = re.compile(r"(?<!`)(?P<ticks>`+)(?!`).*?(?<!`)(?P=ticks)(?!`)", re.DOTALL)
METHOD_REFERENCE = re.compile(r"/pd:|pd:[a-z]|plugins/pd")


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


def _marketplace_package():
    manifest_path = ROOT / ".claude-plugin" / "marketplace.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    source, = (item["source"] for item in manifest["plugins"] if item["name"] == "pd")
    return (ROOT / source).resolve()


def _package_failures(package, canonical_essay):
    failures, contents = [], {}
    package = package.resolve()
    for relative in (PACKAGE_README, METHOD, COMPANION):
        path = package / relative
        if not path.resolve().is_relative_to(package):
            failures.append(f"{relative} lies outside the package")
            continue
        try:
            data = path.read_bytes()
        except FileNotFoundError:
            failures.append(f"missing {relative}")
        except OSError:
            failures.append(f"cannot read {relative}")
        else:
            if data.strip():
                contents[relative] = data
            else:
                failures.append(f"empty {relative}")
    if COMPANION in contents and contents[COMPANION] != canonical_essay:
        failures.append(f"{COMPANION} differs from the canonical essay")

    published_links = (
        (PACKAGE_README, (("Workflow Method", METHOD), ("Workflow Principles", COMPANION))),
        (METHOD, (("Workflow principles", Path(COMPANION.name)),)),
    )
    for page, targets in published_links:
        if page not in contents:
            continue
        try:
            text = contents[page].decode("utf-8")
        except UnicodeDecodeError:
            failures.append(f"cannot read {page} as UTF-8")
            continue
        # A code span closes at an equal run of backticks in the same paragraph.
        paragraphs = re.split(r"\n[ \t]*\n", blank_fences(text))
        visible = "\n\n".join(INLINE_CODE.sub(" ", paragraph) for paragraph in paragraphs)
        links = [
            (link[0].partition("](")[0][1:].casefold(), Path(link[1]))
            for link in MARKDOWN_LINK.finditer(visible)
        ]
        destinations = {href for _, href in links}
        for label, target in targets:
            if target not in destinations:
                failures.append(f"missing relative link from {page} to {target}")
            elif {href for title, href in links if title == label.casefold()} != {target}:
                failures.append(f"{page} link {label!r} must point to {target}")
    return failures


def test_method_package_c1_links_and_companion_bytes():
    assert _package_failures(_marketplace_package(), ESSAY.read_bytes()) == []


def _copy_method_package(original, package):
    for relative in (PACKAGE_README, METHOD, COMPANION):
        target = package / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((original / relative).read_bytes())
    return package


def test_method_package_c2_names_each_fault_in_a_copy(tmp_path):
    original = _marketplace_package()
    canonical_essay = ESSAY.read_bytes()
    assert _package_failures(original, canonical_essay) == []

    def copy_package(name):
        return _copy_method_package(original, tmp_path / name)

    valid = copy_package("complete")
    assert _package_failures(valid, canonical_essay) == []

    missing = copy_package("missing-companion")
    (missing / COMPANION).unlink()
    assert _package_failures(missing, canonical_essay) == [f"missing {COMPANION}"]

    mismatch = copy_package("changed-companion")
    (mismatch / COMPANION).write_bytes(bytes([canonical_essay[0] ^ 1]) + canonical_essay[1:])
    assert _package_failures(mismatch, canonical_essay) == [f"{COMPANION} differs from the canonical essay"]

    empty = copy_package("empty-method")
    (empty / METHOD).write_bytes(b"")
    assert _package_failures(empty, canonical_essay) == [f"empty {METHOD}"]

    for name, page, target in (
        ("wrong-readme-method-link", PACKAGE_README, METHOD),
        ("wrong-readme-essay-link", PACKAGE_README, COMPANION),
        ("wrong-method-essay-link", METHOD, Path(COMPANION.name)),
    ):
        package = copy_package(name)
        source = package / page
        wrong = source.with_name("other.md")
        wrong.write_text("An invented reference for the link fixture.\n", encoding="utf-8")
        original_text = source.read_text(encoding="utf-8")

        def redirect(link):
            if Path(link[1]) == target:
                return link[0].replace(f"({link[1]})", f"({wrong.name})")
            return link[0]

        changed = MARKDOWN_LINK.sub(redirect, original_text)
        assert changed != original_text and wrong.is_file()
        source.write_text(changed, encoding="utf-8")
        assert (package / METHOD).is_file() and (package / COMPANION).is_file()
        assert _package_failures(package, canonical_essay) == [f"missing relative link from {page} to {target}"]


def test_method_package_c2_rejects_swapped_advertised_readme_links(tmp_path):
    package = _copy_method_package(_marketplace_package(), tmp_path / "swapped-links")
    readme = package / PACKAGE_README
    method_link = f"[Workflow Method]({METHOD})"
    essay_link = f"[Workflow Principles]({COMPANION})"
    text = readme.read_text(encoding="utf-8")
    assert method_link in text and essay_link in text
    readme.write_text(
        text.replace(method_link, f"[Workflow Method]({COMPANION})")
        .replace(essay_link, f"[Workflow Principles]({METHOD})"),
        encoding="utf-8",
    )
    assert (package / METHOD).is_file() and (package / COMPANION).is_file()
    assert _package_failures(package, ESSAY.read_bytes()) == [
        f"{PACKAGE_README} link 'Workflow Method' must point to {METHOD}",
        f"{PACKAGE_README} link 'Workflow Principles' must point to {COMPANION}",
    ]


def test_method_package_c2_rejects_fenced_links_as_visible_evidence(tmp_path):
    canonical = ESSAY.read_bytes()
    findings, expected = [], []
    for page, label, target in (
        (PACKAGE_README, "Workflow Method", METHOD),
        (METHOD, "Workflow principles", Path(COMPANION.name)),
    ):
        package = _copy_method_package(_marketplace_package(), tmp_path / page.stem)
        source = package / page
        text = source.read_text(encoding="utf-8")
        link = f"[{label}]({target})"
        assert link in text
        other = source.with_name("other.md")
        other.write_text("An invented substitute for the link fixture.\n", encoding="utf-8")
        source.write_text(
            text.replace(link, f"[{label}]({other.name})") + f"\n```markdown\n{link}\n```\n",
            encoding="utf-8",
        )
        assert other.is_file() and (package / METHOD).is_file() and (package / COMPANION).is_file()
        findings.append(_package_failures(package, canonical))
        expected.append([f"missing relative link from {page} to {target}"])
    assert findings == expected


def test_method_package_c2_rejects_inline_code_as_visible_link_evidence(tmp_path):
    canonical = ESSAY.read_bytes()
    findings, expected = [], []
    for page, label, target, ticks in (
        (PACKAGE_README, "Workflow Method", METHOD, "`"),
        (METHOD, "Workflow principles", Path(COMPANION.name), "``"),
    ):
        package = _copy_method_package(_marketplace_package(), tmp_path / page.stem)
        source = package / page
        text = source.read_text(encoding="utf-8")
        link = f"[{label}]({target})"
        assert link in text
        source.write_text(text.replace(link, f"{ticks}{link}{ticks}"), encoding="utf-8")
        assert (package / METHOD).is_file() and (package / COMPANION).is_file()
        findings.append(_package_failures(package, canonical))
        expected.append([f"missing relative link from {page} to {target}"])
    assert findings == expected


def _method_reference_failures(path):
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError):
        return [f"cannot read {path.name}"]
    return [f"{path.name}:{number}: {line}" for number, line in enumerate(lines, 1) if METHOD_REFERENCE.search(line)]


def test_method_reference_c3_shipped_guide_has_zero_matches():
    assert _method_reference_failures(_marketplace_package() / METHOD) == []


def test_method_reference_c3_reports_exact_matching_lines_and_missing_file(tmp_path):
    fixture = tmp_path / "invented-method.md"
    fixture.write_text(
        "A portable introduction.\n"
        "The literal /pd: followed by whitespace.\n"
        "This line has no tool reference.\n"
        "The literal pd:a marks the second form.\n"
        "The literal plugins/pd marks the third form.\n",
        encoding="utf-8",
    )
    assert _method_reference_failures(fixture) == [
        "invented-method.md:2: The literal /pd: followed by whitespace.",
        "invented-method.md:4: The literal pd:a marks the second form.",
        "invented-method.md:5: The literal plugins/pd marks the third form.",
    ]
    assert _method_reference_failures(tmp_path / "missing-method.md") == ["cannot read missing-method.md"]


def test_method_reference_c3_rejects_a_present_invalid_utf8_method(tmp_path):
    fixture = tmp_path / "invalid-method.md"
    fixture.write_bytes(b"An invented Method document.\n\xff\n")
    assert fixture.is_file()
    assert _method_reference_failures(fixture) == ["cannot read invalid-method.md"]
