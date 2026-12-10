import json
import re
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from pd_common import ISSUE_RE, blank_fences, parse_log, sections, split_frontmatter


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


def test_method_contract_example_c8_locates_the_required_worked_parent_case():
    guide = (_marketplace_package() / METHOD).read_text(encoding="utf-8")
    readiness = " ".join(sections(blank_fences(guide))["Decide whether the task is ready"].split())
    assert (
        "The task contract requires a worked example for a case supplied by the parent. "
        "Find it in `## Why` or follow the example reference named there."
    ) in readiness


def test_method_performed_stage_c9_locates_objective_and_routes_absence():
    guide = (_marketplace_package() / METHOD).read_text(encoding="utf-8")
    stages = " ".join(sections(blank_fences(guide))["Give every stage an objective and a check"].split())
    assert (
        "For a stage you are performing, read its objective in that stage's entry under `## Stages` "
        "in the supplied task record. Ask the task's assigner to supply a missing objective before relying on it."
    ) in stages


METHOD_ITEM_ID = "2026-12-02-principles-method-for-every-task"
METHOD_ITEM = Path("docs/dev_artifacts/workitems") / METHOD_ITEM_ID
METHOD_BRANCH = f"workitem/{METHOD_ITEM_ID}"
METHOD_SOURCE = Path("plugins/pd") / METHOD
METHOD_INVALIDATION = "prior Method B1, B2 and B3 evidence"
METHOD_COMMIT = re.compile(r"[0-9a-f]{40}")
METHOD_CALVIN_LIMIT = 3
METHOD_QA = f"test -s {METHOD_SOURCE}"
INVENTED_METHOD_BASIS = "Follow principle 13 and use the advisory implementation stage.\n"
INVENTED_FLOOR_RECORD = Path("docs/dev_artifacts/workitems/2026-12-03-floor-checks-and-bounds-on-every-task/shape.md")
REOPEN_DEPENDENCIES = {
    "method": (METHOD_SOURCE, INVENTED_METHOD_BASIS + "Use a staged draft.\n",
               INVENTED_METHOD_BASIS + "Use a committed draft.\n",
               f"{METHOD_SOURCE} changes the draft requirement from staged to committed."),
    "indirect-essay": (
        ESSAY.relative_to(ROOT),
        "Principle 13 relies on principle 11.\nPrinciple 11 permits a staged draft.\n",
        "Principle 13 relies on principle 11.\nPrinciple 11 requires a committed draft.\n",
        f"{ESSAY.relative_to(ROOT)} changes principle 11's draft rule from staged to committed. "
        "The Method relies on it through principle 13.",
    ),
    "floor-value": (
        INVENTED_FLOOR_RECORD, "Advisory stage: implementation.\n", "Advisory stage: build.\n",
        f"{INVENTED_FLOOR_RECORD} changes the advisory stage from implementation to build.",
    ),
    "unrelated": (Path("unrelated.md"), "Draft meeting agenda.\n", "Final meeting agenda.\n", None),
}


def _method_receipt(minute, heading, *lines):
    return "\n".join((f"\n## 2026-01-01 09:{minute:02d}+08:00 {heading}", *lines, ""))


def _method_review_and_scan(commits, minute):
    return (
        _method_receipt(minute, "review Method B1 — Independent reader",
                        f"Commit: {commits['B1']}", "Verdict: approved")
        + _method_receipt(minute + 1, "note Method B2", f"Commit: {commits['B2']}",
                          f"File: {METHOD_SOURCE}", "Matches: 0")
    )


def _method_calvin(commit, cycle, minute, *, blockers=0):
    return _method_receipt(minute, "review Method B3 — Calvin reviewer", f"Commit: {commit}",
                           f"Cycle: {cycle}", f"Ledger: invented-ledger-cycle-{cycle}.md", f"Blockers: {blockers}")


def _method_readme(state, phase, reason):
    return (
        f"---\nid: {METHOD_ITEM_ID}\ntype: workitem\nstatus: {state}\nphase: {phase}\n"
        f"mode: standard\nstage: production\nbranch: {METHOD_BRANCH}\n---\n"
        f"# Invented Method work item\n\n## Now\n\n{reason}\n"
    )


def _method_reopen_fixture(repo, dependency, *, reopen_readme=None, complete_reopen_entry=True):
    item = repo.root / METHOD_ITEM
    item.mkdir(parents=True)
    readme = item / "README.md"
    log = item / "log.md"
    (repo.root / ".claude/pd.local.md").write_text(
        f"---\nartifacts_root: docs/dev_artifacts\nsop: 1\nsource_paths: [plugins/pd/]\n"
        f"qa_battery:\n  - {METHOD_QA}\n---\n", encoding="utf-8",
    )
    for relative, before, _, _ in REOPEN_DEPENDENCIES.values():
        path = repo.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(before, encoding="utf-8")
    readme.write_text(_method_readme("active", "verify", "Prepare the invented Method."), encoding="utf-8")
    log.write_text("# Log\n", encoding="utf-8")
    method = repo.root / METHOD_SOURCE
    complete_method = method.read_text(encoding="utf-8")
    drafts = []
    for open_question in ("How is the draft selected?", "Who checks the draft?"):
        method.write_text(complete_method + open_question + "\n", encoding="utf-8")
        repo.git("add", "-A")
        repo.git("commit", "-qm", "Save invented Method draft for review")
        drafts.append(repo.git("rev-parse", "HEAD"))
    method.write_text(complete_method, encoding="utf-8")
    repo.git("add", "-A")
    repo.git("commit", "-qm", "Prepare invented Method for QA")
    old_qa = repo.git("rev-parse", "HEAD")
    qa = subprocess.run(["/bin/bash", "-c", METHOD_QA], cwd=repo.root, capture_output=True, text=True)
    assert qa.returncode == 0, qa.stderr
    old_evidence = "".join(_method_calvin(commit, cycle, cycle, blockers=1) for cycle, commit in enumerate(drafts, 1))
    old_evidence += _method_receipt(3, "qa", f"Commit: {old_qa}", f"Ran: `{METHOD_QA}` -> pass")
    old_evidence += _method_review_and_scan(dict.fromkeys(("B1", "B2"), old_qa), 4)
    old_evidence += _method_calvin(old_qa, 3, 6)
    finished_readme = _method_readme("done", "finish", "The invented Method has closed.")
    readme.write_text(finished_readme, encoding="utf-8")
    log.write_text("# Log\n" + old_evidence, encoding="utf-8")
    prior_log = log.read_bytes()
    repo.git("add", "-A")
    repo.git("commit", "-qm", "Close invented Method and retain prior QA")
    finished = repo.git("rev-parse", "HEAD")
    repo.git("branch", METHOD_BRANCH, finished)

    repo.git("switch", "-c", f"workitem/invented-{dependency}-change")
    changed, _, after, reason = REOPEN_DEPENDENCIES[dependency]
    (repo.root / changed).write_text(after, encoding="utf-8")
    if reason:
        readme.write_text(reopen_readme or _method_readme("active", "verify", reason), encoding="utf-8")
        details = (f"Reason: {reason}", f"Invalidates: {METHOD_INVALIDATION}") if complete_reopen_entry else ()
        log.write_bytes(prior_log + _method_receipt(
            10, "phase finish -> verify (back)", *details, f"Method B4: {finished}",
        ).encode("utf-8"))
    repo.git("add", "-A")
    repo.git("commit", "-qm", f"Change invented {dependency} dependency")
    change_commit = repo.git("rev-parse", "HEAD")
    repo.git("switch", METHOD_BRANCH)
    repo.git("merge", "--no-ff", "-m", "Bring change into the canonical Method branch", change_commit)
    candidate = repo.git("rev-parse", "HEAD")
    assert candidate != change_commit and repo.tip(METHOD_BRANCH) == candidate
    assert repo.git("merge-base", change_commit, candidate) == change_commit
    assert repo.git("merge-base", old_qa, candidate) == old_qa
    return SimpleNamespace(
        root=repo.root, item=item, log=log.read_text(encoding="utf-8"), prior_log=prior_log,
        readme=readme.read_text(encoding="utf-8"), finished_readme=finished_readme, finished=finished,
        old_qa=old_qa, change_commit=change_commit, candidate=candidate, changed=changed, reason=reason,
    )


@pytest.mark.parametrize("dependency", REOPEN_DEPENDENCIES)
def test_method_reopen_c4_dependency_change_joins_canonical_branch(pd_repo, dependency):
    rehearsal = _method_reopen_fixture(pd_repo, dependency)
    readme_relative = METHOD_ITEM / "README.md"
    log_relative = METHOD_ITEM / "log.md"
    changed_paths = {str(rehearsal.changed)}
    if rehearsal.reason:
        changed_paths.update((str(readme_relative), str(log_relative)))
    assert set(pd_repo.git("diff", "--name-only", rehearsal.finished, rehearsal.change_commit).splitlines()) == changed_paths
    assert pd_repo.git("show", f"{rehearsal.change_commit}:{readme_relative}") == rehearsal.readme.rstrip()
    assert pd_repo.git("show", f"{rehearsal.change_commit}:{log_relative}") == rehearsal.log.rstrip()
    assert (rehearsal.root / rehearsal.changed).read_text(encoding="utf-8") == REOPEN_DEPENDENCIES[dependency][2]
    assert (rehearsal.item / "log.md").read_bytes().startswith(rehearsal.prior_log)
    if rehearsal.reason:
        fields, body, _ = split_frontmatter(rehearsal.readme)
        assert (fields["status"], fields["phase"], fields["branch"]) == ("active", "verify", METHOD_BRANCH)
        now = sections(body)["Now"].strip()
        assert now == rehearsal.reason
        entry = parse_log(rehearsal.log)[-1]
        assert (entry["kind"], entry["rest"]) == ("phase", "finish -> verify (back)")
        assert entry["body"][:3] == [f"Reason: {rehearsal.reason}", f"Invalidates: {METHOD_INVALIDATION}",
                                     f"Method B4: {rehearsal.finished}"]
        details = {
            "method": ("staged", "committed", "draft"),
            "indirect-essay": ("principle 11", "principle 13", "staged", "committed"),
            "floor-value": ("advisory stage", "implementation", "build"),
        }[dependency]
        for description in (now, entry["body"][0].removeprefix("Reason: ")):
            assert str(rehearsal.changed) in description
            assert all(detail in description for detail in details)
    else:
        assert rehearsal.readme == rehearsal.finished_readme
        assert (rehearsal.item / "log.md").read_bytes() == rehearsal.prior_log

    guidance = sections((ROOT / "CLAUDE.md").read_text(encoding="utf-8")).get("Reopen the Workflow Method", "")
    frontmatter_instruction = (
        f"Set `status: active`, `phase: verify` and `branch: {METHOD_BRANCH}` in the frontmatter."
    )
    expected = (str(METHOD_ITEM), "previously finished", "Method file", "through another rule", "Floor record value",
                frontmatter_instruction, "`Now`", "`phase finish -> verify (back)`",
                "`Reason`", "`Invalidates`", "`Method B4:", "canonical branch", "before reproof")
    assert not [requirement for requirement in expected if requirement not in " ".join(guidance.split())], guidance


def _method_field(entry, key):
    if entry is None:
        return None
    prefix = f"{key}: "
    values = [line.removeprefix(prefix).strip() for line in entry["body"] if line.startswith(prefix)]
    if len(values) != 1:
        return None
    return values[0] or None


def _method_git_read(repository, *arguments):
    result = subprocess.run(
        ["git", "--no-optional-locks", "--no-replace-objects", *arguments], cwd=repository, capture_output=True,
    )
    return result.stdout if result.returncode == 0 and not result.stderr else None


def _method_entry_matches(stored, expected):
    return (stored is not None and stored["heading"] == expected["heading"]
            and "\n".join(stored["body"]).rstrip() == "\n".join(expected["body"]).rstrip())


def _method_handoff_matches(repository, candidate, entry, closed):
    marker_line, = (line for line, text in enumerate(entry["body"], entry["line"] + 1)
                    if text.startswith("Method B4: "))
    provenance = _method_git_read(repository, "blame", "--line-porcelain", "--ignore-revs-file", "",
                                  "-L", f"{marker_line},{marker_line}", candidate, "--", str(METHOD_ITEM / "log.md"))
    if not provenance:
        return False
    location = provenance.partition(b"\n")[0].split()
    if len(location) < 3 or not location[1].isdigit():
        return False
    handoff = location[0].decode("ascii")
    if not METHOD_COMMIT.fullmatch(handoff) or handoff == closed:
        return False
    if _method_git_read(repository, "merge-base", "--is-ancestor", closed, handoff) is None:
        return False
    readme = _method_git_read(repository, "show", f"{handoff}:{METHOD_ITEM / 'README.md'}")
    handoff_log = _method_git_read(repository, "show", f"{handoff}:{METHOD_ITEM / 'log.md'}")
    if not readme or not handoff_log:
        return False
    handoff_entry_line = int(location[1]) - (marker_line - entry["line"])
    try:
        fields, _, _ = split_frontmatter(readme.decode("utf-8"))
        handoff_entries = parse_log(handoff_log.decode("utf-8"))
    except ValueError:
        return False
    expected = {"status": "active", "phase": "verify", "id": METHOD_ITEM_ID, "branch": METHOD_BRANCH}
    if not fields or any(fields.get(key) != value for key, value in expected.items()):
        return False
    stored = next((item for item in handoff_entries if item["line"] == handoff_entry_line), None)
    return _method_entry_matches(stored, entry)


def _method_reopened_from(repository, candidate, log_text, entry, prior_scope):
    closed = _method_field(entry, "Method B4")
    if (repository is None or not closed or not METHOD_COMMIT.fullmatch(closed) or closed == candidate
            or not _method_field(entry, "Reason") or _method_field(entry, "Invalidates") != METHOD_INVALIDATION):
        return None
    if _method_git_read(repository, "merge-base", "--is-ancestor", closed, candidate) is None:
        return None

    readme = _method_git_read(repository, "show", f"{closed}:{METHOD_ITEM / 'README.md'}")
    closed_log = _method_git_read(repository, "show", f"{closed}:{METHOD_ITEM / 'log.md'}")
    candidate_log = _method_git_read(repository, "show", f"{candidate}:{METHOD_ITEM / 'log.md'}")
    prefix = ("\n".join(log_text.split("\n")[:entry["line"] - 1]) + "\n").encode("utf-8")
    if (not readme or not closed_log or not candidate_log or len(closed_log.splitlines()) < prior_scope
            or not prefix.startswith(closed_log) or not candidate_log.startswith(prefix)):
        return None
    try:
        fields, _, _ = split_frontmatter(readme.decode("utf-8"))
        stored = next((e for e in parse_log(candidate_log.decode("utf-8")) if e["line"] == entry["line"]), None)
    except ValueError:
        return None
    if not fields or (fields.get("status"), fields.get("phase")) != ("done", "finish"):
        return None
    if not _method_entry_matches(stored, entry):
        return None
    return closed if _method_handoff_matches(repository, candidate, stored, closed) else None


def _method_has_blocker(entry):
    return any(issue and issue["sev"] == "blocker" for issue in map(ISSUE_RE.match, entry["body"]))


def _method_calvin_blocked(entry):
    count = _method_field(entry, "Blockers")
    if not re.fullmatch(r"[0-9]+", count or ""):
        return None
    return bool(count.strip("0")) or _method_has_blocker(entry)


def _method_calvin_history_problems(reports):
    problems = []
    previous_clear = None
    for cycle, report in enumerate(reports, 1):
        commit = _method_field(report, "Commit")
        blocked = _method_calvin_blocked(report)
        problem = None
        if not commit or not METHOD_COMMIT.fullmatch(commit):
            problem = "needs one full Commit field"
        elif not _method_field(report, "Ledger"):
            problem = "needs a ledger pointer"
        elif blocked is None:
            problem = "needs a nonnegative Blockers count"
        elif commit == previous_clear:
            problem = f"repeats a clean review of {commit}"
        if problem:
            problems.append(f"B3 Calvin report {cycle} {problem}")
        previous_clear = commit if blocked is False and not problem else None
    return problems


def _method_proof_problem(proof, entry, commit, candidate, scope):
    if entry is None:
        return {"B1": "B1 has no independent review", "B2": "B2 has no recorded scan",
                "B3": "B3 has no Calvin report"}[proof]
    if not commit or not METHOD_COMMIT.fullmatch(commit):
        return f"{proof} needs one full Commit field"
    if commit != candidate:
        return f"{proof} names {commit}, expected {candidate}"
    if entry["line"] <= scope:
        return f"{proof} predates the recorded Method reopening"
    if proof == "B1" and (_method_field(entry, "Verdict") != "approved" or _method_has_blocker(entry)):
        return "B1 needs an approved independent review"
    if proof == "B2" and (_method_field(entry, "File") != str(METHOD_SOURCE) or _method_field(entry, "Matches") != "0"):
        return f"B2 needs a zero-match scan of {METHOD_SOURCE}"
    if proof == "B3" and _method_calvin_blocked(entry):
        return "B3 latest Calvin report has blockers"
    return None


def compare_method_evidence(log_text, candidate, *, repository=None):
    """Compare the Method log's evidence and report the current Calvin count without writes."""
    entries = parse_log(log_text)
    valid_candidate = METHOD_COMMIT.fullmatch(candidate)
    problems = [] if valid_candidate else ["candidate needs a full commit ID"]
    scope, reopened_from = 0, None
    receipts = {"B1": [], "B2": [], "B3": []}
    for entry in entries:
        kind, title = entry["kind"], entry["rest"]
        if kind == "phase" and title == "finish -> verify (back)" and any(
            line.startswith("Method B4:") for line in entry["body"]
        ):
            closed = valid_candidate and _method_reopened_from(repository, candidate, log_text, entry, scope)
            if closed:
                scope, reopened_from = entry["line"], closed
            else:
                problems.append(f"B4 {entry['ref']} needs a committed canonical active Verify handoff from a done ancestor")
        elif kind == "note" and title == "Method B2":
            receipts["B2"].append(entry)
        elif kind == "review":
            for proof in ("B1", "B3"):
                prefix = f"Method {proof} — "
                if title.startswith(prefix) and title.removeprefix(prefix).strip():
                    receipts[proof].append(entry)

    commits = {}
    for proof, reports in receipts.items():
        latest = reports[-1] if reports else None
        commits[proof] = _method_field(latest, "Commit")
        problem = _method_proof_problem(proof, latest, commits[proof], candidate, scope)
        if problem:
            problems.append(problem)

    calvin = [entry for entry in receipts["B3"] if entry["line"] > scope]
    if len(calvin) > METHOD_CALVIN_LIMIT:
        problems.append("B3 Calvin count exceeds three reports")
    elif any(_method_field(entry, "Cycle") != str(cycle) for cycle, entry in enumerate(calvin, 1)):
        problems.append("B3 Calvin report numbers must follow the current scope's count")
    problems.extend(_method_calvin_history_problems(calvin))

    cap = None
    cap_entry = next((entry for entry in entries if entry["kind"] == "capped"
                      and entry["rest"] == "Method B3" and entry["line"] > scope), None)
    if cap_entry:
        spent = sum(entry["line"] < cap_entry["line"] for entry in calvin)
        assessor = _method_field(cap_entry, "Assessor")
        outcome = _method_field(cap_entry, "Outcome")
        if spent == METHOD_CALVIN_LIMIT and _method_field(cap_entry, "Cycles") == str(spent) and assessor and outcome:
            cap = {"ref": cap_entry["ref"], "cycles": spent, "assessor": assessor, "outcome": outcome}
            problems.append(f"B3 capped after {spent} reports at {cap_entry['ref']}")
        else:
            problems.append("B3 cap needs three counted reports, an independent assessor and an outcome")
    elif len(calvin) >= METHOD_CALVIN_LIMIT and any(problem.startswith("B3 ") for problem in problems):
        problems.append("B3 Calvin count is spent; record the independent assessment")

    return {"candidate": candidate, "ok": not problems, "problems": problems, "commits": commits,
            "calvin_cycles": len(calvin), "reopened_from": reopened_from, "cap": cap}


@pytest.mark.parametrize("dependency", ("method", "floor-value"))
def test_method_evidence_c5_compares_exact_commits_even_when_verify_accepts_old_qa(pd_repo, dependency):
    rehearsal = _method_reopen_fixture(pd_repo, dependency)
    gate = subprocess.run(
        ["/bin/bash", str(ROOT / "plugins/pd/scripts/phase-gate.sh"), "verify", str(rehearsal.item)],
        cwd=rehearsal.root, capture_output=True, text=True,
    )
    assert gate.stderr == ""
    if dependency == "method":
        assert gate.returncode == 1
        prefix = (
            f"GATE FAIL [verify]: source, test or fixture files changed since the qa commit {rehearsal.old_qa}; "
            "run QA again: "
        )
        assert gate.stdout.startswith(prefix)
        assert set(gate.stdout.strip().removeprefix(prefix).split(", ")) == {str(rehearsal.changed)}
    else:
        assert gate.returncode == 0, gate.stdout
        assert gate.stdout.strip() == f"GATE PASS [verify] {rehearsal.item}"
    qa, = (entry for entry in parse_log(rehearsal.log) if entry["kind"] == "qa")
    assert qa["body"][:2] == [f"Commit: {rehearsal.old_qa}", f"Ran: `{METHOD_QA}` -> pass"]

    results = compare_method_evidence(rehearsal.log, rehearsal.candidate, repository=rehearsal.root)
    assert not results["ok"]
    assert results["reopened_from"] == rehearsal.finished
    assert results["calvin_cycles"] == 0
    assert results["commits"] == dict.fromkeys(("B1", "B2", "B3"), rehearsal.old_qa)
    assert results["problems"] == [
        f"{proof} names {rehearsal.old_qa}, expected {rehearsal.candidate}" for proof in ("B1", "B2", "B3")
    ]

    new_commits = dict.fromkeys(("B1", "B2", "B3"), rehearsal.candidate)
    refreshed = rehearsal.log + _method_review_and_scan(new_commits, 11) + _method_calvin(rehearsal.candidate, 1, 13)
    assert compare_method_evidence(refreshed, rehearsal.candidate, repository=rehearsal.root)["ok"]


@pytest.mark.parametrize("stale_proof", (None, "B1", "B2", "B3"), ids=("matched", "stale-b1", "stale-b2", "stale-b3"))
def test_method_evidence_c6_requires_each_commit_and_a_genuine_reset(pd_repo, stale_proof):
    rehearsal = _method_reopen_fixture(pd_repo, "indirect-essay")
    commits = dict.fromkeys(("B1", "B2", "B3"), rehearsal.candidate)
    if stale_proof:
        commits[stale_proof] = rehearsal.old_qa
    refreshed = rehearsal.log + _method_review_and_scan(commits, 11) + _method_calvin(commits["B3"], 1, 13)
    result = compare_method_evidence(refreshed, rehearsal.candidate, repository=rehearsal.root)
    assert result["ok"] is (stale_proof is None)
    assert result["candidate"] == rehearsal.candidate
    assert result["commits"] == commits
    assert result["calvin_cycles"] == 1
    assert result["reopened_from"] == rehearsal.finished
    assert result["cap"] is None
    expected = [f"{stale_proof} names {rehearsal.old_qa}, expected {rehearsal.candidate}"] if stale_proof else []
    assert result["problems"] == expected

    if stale_proof is None:
        # The old QA commit is an ancestor but its README was still active.
        unsupported = refreshed.replace(f"Method B4: {rehearsal.finished}", f"Method B4: {rehearsal.old_qa}")
        refused = compare_method_evidence(unsupported, rehearsal.candidate, repository=rehearsal.root)
        assert not refused["ok"]
        assert refused["reopened_from"] is None
        assert any(problem.startswith("B4 ") for problem in refused["problems"])


@pytest.mark.parametrize("handoff", ("valid-then-closed", "closed", "wrong-phase", "wrong-id", "wrong-branch"))
def test_method_evidence_c6_reads_canonical_readme_at_the_committed_handoff(pd_repo, handoff):
    reason = REOPEN_DEPENDENCIES["method"][3]
    active = _method_readme("active", "verify", reason)
    closed = _method_readme("done", "finish", "The invented Method closed again.")
    handoff_readme = {
        "valid-then-closed": active,
        "closed": closed,
        "wrong-phase": _method_readme("active", "implement", reason),
        "wrong-id": active.replace(f"id: {METHOD_ITEM_ID}", "id: invented-other-task"),
        "wrong-branch": active.replace(f"branch: {METHOD_BRANCH}", "branch: workitem/invented-other-task"),
    }[handoff]
    rehearsal = _method_reopen_fixture(pd_repo, "method", reopen_readme=handoff_readme)
    assert pd_repo.git("show", f"{rehearsal.change_commit}:{METHOD_ITEM / 'README.md'}") == handoff_readme.rstrip()
    current_readme = closed if handoff == "valid-then-closed" else active
    (rehearsal.item / "README.md").write_text(current_readme, encoding="utf-8")
    pd_repo.git("add", str(METHOD_ITEM / "README.md"))
    pd_repo.git("commit", "-qm", "Advance invented Method README after committed handoff")
    candidate = pd_repo.tip(METHOD_BRANCH)
    assert pd_repo.git("show", f"{candidate}:{METHOD_ITEM / 'README.md'}") == current_readme.rstrip()
    assert pd_repo.git("show", f"{candidate}:{METHOD_ITEM / 'log.md'}") == rehearsal.log.rstrip()
    assert pd_repo.git("merge-base", rehearsal.finished, rehearsal.change_commit) == rehearsal.finished

    refreshed = rehearsal.log + _method_review_and_scan(dict.fromkeys(("B1", "B2"), candidate), 11)
    refreshed += _method_calvin(candidate, 1, 13)
    result = compare_method_evidence(refreshed, candidate, repository=rehearsal.root)
    if handoff == "valid-then-closed":
        assert result["ok"] and result["problems"] == []
        assert result["reopened_from"] == rehearsal.finished and result["calvin_cycles"] == 1
    else:
        assert not result["ok"]
        assert result["reopened_from"] is None
        assert any(problem.startswith("B4 ") for problem in result["problems"])


def test_method_evidence_c6_refuses_reopen_details_committed_after_the_handoff(pd_repo):
    rehearsal = _method_reopen_fixture(pd_repo, "method", complete_reopen_entry=False)
    readme_path, log_path = METHOD_ITEM / "README.md", METHOD_ITEM / "log.md"
    marker = f"Method B4: {rehearsal.finished}"
    heading = "phase finish -> verify (back)"
    incomplete = pd_repo.git("show", f"{rehearsal.change_commit}:{log_path}")
    assert incomplete == rehearsal.log.rstrip()
    entry = parse_log(incomplete)[-1]
    assert (entry["kind"], entry["rest"], entry["body"]) == ("phase", "finish -> verify (back)", [marker])
    assert pd_repo.git("show", f"{rehearsal.change_commit}:{readme_path}") == rehearsal.readme.rstrip()
    fields, _, _ = split_frontmatter(rehearsal.readme)
    assert (fields["status"], fields["phase"], fields["id"], fields["branch"]) == (
        "active", "verify", METHOD_ITEM_ID, METHOD_BRANCH,
    )
    assert pd_repo.git("show", f"{rehearsal.finished}:{readme_path}") == rehearsal.finished_readme.rstrip()
    assert pd_repo.git("merge-base", rehearsal.finished, rehearsal.change_commit) == rehearsal.finished

    complete_log = rehearsal.prior_log.decode("utf-8") + _method_receipt(
        10, heading, f"Reason: {rehearsal.reason}", f"Invalidates: {METHOD_INVALIDATION}", marker,
    )
    (rehearsal.root / log_path).write_text(complete_log, encoding="utf-8")
    (rehearsal.root / readme_path).write_text(rehearsal.finished_readme, encoding="utf-8")
    pd_repo.git("add", str(readme_path), str(log_path))
    pd_repo.git("commit", "-qm", "Supply missing invented reopening details after returning to done")
    candidate = pd_repo.tip(METHOD_BRANCH)
    assert pd_repo.git("show", f"{candidate}:{log_path}") == complete_log.rstrip()
    assert pd_repo.git("show", f"{candidate}:{readme_path}") == rehearsal.finished_readme.rstrip()
    line = complete_log.splitlines().index(marker) + 1
    origin = pd_repo.git("blame", "--line-porcelain", "-L", f"{line},{line}", candidate, "--", str(log_path))
    assert origin.splitlines()[0].split()[0] == rehearsal.change_commit

    refreshed = complete_log + _method_review_and_scan(dict.fromkeys(("B1", "B2"), candidate), 11)
    refreshed += _method_calvin(candidate, 1, 13)
    result = compare_method_evidence(refreshed, candidate, repository=rehearsal.root)
    assert not result["ok"]
    assert result["reopened_from"] is None
    assert any(problem.startswith("B4 ") for problem in result["problems"])


@pytest.mark.parametrize("cycle", (1, 2, 3))
def test_method_evidence_c7_clear_cycle_passes_and_edits_reuse_the_count(cycle):
    revisions = ["a" * 40, "b" * 40, "c" * 40][:cycle]
    candidate = revisions[-1]
    log = "# Log\n"
    for number, commit in enumerate(revisions, 1):
        # Cycle two preserves a clean first report followed by an edit. Cycle three clears for the first time.
        minute = 3 * number - 2
        blocked = cycle == 3 and number < 3
        log += _method_review_and_scan(dict.fromkeys(("B1", "B2"), commit), minute)
        log += _method_calvin(commit, number, minute + 2, blockers=int(blocked))
        intermediate = compare_method_evidence(log, commit)
        assert intermediate["ok"] is not blocked and intermediate["calvin_cycles"] == number
        assert intermediate["problems"] == (["B3 latest Calvin report has blockers"] if blocked else [])
    result = compare_method_evidence(log, candidate)
    assert result["ok"] and result["problems"] == []
    assert result["commits"] == dict.fromkeys(("B1", "B2", "B3"), candidate)
    assert result["calvin_cycles"] == cycle


@pytest.mark.parametrize("damaged, replacement, problem", (
    (None, None, None),
    ("Commit", None, "needs one full Commit field"),
    ("Commit", "Commit: abc1234", "needs one full Commit field"),
    ("Ledger", None, "needs a ledger pointer"),
    ("Blockers", None, "needs a nonnegative Blockers count"),
    ("Blockers", "Blockers: -1", "needs a nonnegative Blockers count"),
    ("Blockers", "Blockers: unclear", "needs a nonnegative Blockers count"),
), ids=("complete", "no-commit", "short-commit", "no-ledger", "no-count", "negative-count", "nonnumeric-count"))
def test_method_evidence_c7_checks_every_counted_report(damaged, replacement, problem):
    previous, candidate = "a" * 40, "b" * 40
    first = _method_calvin(previous, 1, 3, blockers=1)
    if damaged:
        original, = (line for line in first.splitlines() if line.startswith(f"{damaged}: "))
        first = first.replace(original + "\n", replacement + "\n" if replacement else "")
    log = _method_review_and_scan(dict.fromkeys(("B1", "B2"), candidate), 1)
    log += first + _method_calvin(candidate, 2, 4)
    result = compare_method_evidence(log, candidate)
    assert result["calvin_cycles"] == 2
    assert result["commits"] == dict.fromkeys(("B1", "B2", "B3"), candidate)
    assert result["ok"] is (damaged is None)
    assert result["problems"] == ([f"B3 Calvin report 1 {problem}"] if problem else [])


def test_method_evidence_c7_clear_report_ends_review_of_the_same_commit():
    candidate = "a" * 40
    log = _method_review_and_scan(dict.fromkeys(("B1", "B2"), candidate), 1)
    log += _method_calvin(candidate, 1, 3)
    assert compare_method_evidence(log, candidate)["ok"]
    repeated = compare_method_evidence(log + _method_calvin(candidate, 2, 4), candidate)
    assert not repeated["ok"]
    assert repeated["problems"] == [f"B3 Calvin report 2 repeats a clean review of {candidate}"]


def test_method_evidence_c7_cap_guidance_adds_fields_to_the_standard_entry():
    guidance = sections((ROOT / "CLAUDE.md").read_text(encoding="utf-8"))["Reopen the Workflow Method"]
    for name in ("Deferred", "Follow-ups", "Decisions", "Assumptions"):
        assert f"`{name}`" in guidance
    assert "standard `capped`" in guidance
    assert "Add `Cycles: 3`" in guidance


@pytest.mark.parametrize("state", ("missing", "latest-blocked", "fourth", "edited-after-three", "refused-restart"))
def test_method_evidence_c7_stops_on_missing_blocking_or_spent_calvin_reports(state):
    previous, edited = "a" * 40, "b" * 40
    log = _method_review_and_scan(dict.fromkeys(("B1", "B2"), previous), 1)
    candidate = previous
    count, problem = 0, "B3 has no Calvin report"
    if state == "latest-blocked":
        log += _method_calvin("c" * 40, 1, 3) + _method_calvin(previous, 2, 4, blockers=1)
        count, problem = 2, "B3 latest Calvin report has blockers"
    elif state != "missing":
        log += _method_calvin("c" * 40, 1, 3, blockers=1) + _method_calvin("d" * 40, 2, 4, blockers=1)
        log += _method_calvin(previous, 3, 5)
        candidate = edited
        log += _method_review_and_scan(dict.fromkeys(("B1", "B2"), candidate), 6)
        if state == "fourth":
            log += _method_calvin(candidate, 4, 8)
            count, problem = 4, "B3 Calvin count exceeds three reports"
        else:
            count, problem = 3, f"B3 names {previous}, expected {edited}"
            if state == "refused-restart":
                log += _method_receipt(9, "capped Method B3", "Deferred: none", "Follow-ups: none",
                                       "Decisions: none", "Assumptions: none", "Cycles: 3", "Assessor: Independent editor",
                                       "Outcome: Revise the scope in a separate work item.")
                capped = compare_method_evidence(log, candidate)
                assert not capped["ok"] and capped["calvin_cycles"] == 3
                assert capped["cap"] == {"ref": "capped@2026-01-01 09:09+08:00", "cycles": 3,
                                         "assessor": "Independent editor", "outcome": "Revise the scope in a separate work item."}
                log += _method_receipt(10, "phase finish -> verify (back)",
                                       "Reason: An ordinary security review returned findings.",
                                       "Invalidates: Prior security proof.")
                log += _method_calvin(edited, 1, 11)
                count, problem = 4, "B3 Calvin count exceeds three reports"
    result = compare_method_evidence(log, candidate)
    assert not result["ok"] and problem in result["problems"]
    assert result["calvin_cycles"] == count
    assert result["reopened_from"] is None
    if state == "refused-restart":
        assert result["cap"] == {"ref": "capped@2026-01-01 09:09+08:00", "cycles": 3,
                                 "assessor": "Independent editor", "outcome": "Revise the scope in a separate work item."}
    else:
        assert result["cap"] is None
