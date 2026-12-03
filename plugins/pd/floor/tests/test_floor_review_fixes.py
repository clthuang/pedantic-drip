"""Fixes for the review's open blockers R2, R3, R5-R9 (one test per blocker, each red before its fix)."""
import checks
import facts
import record
import shell

from conftest import ALPHA_ID

ARTIFACTS = "docs/dev_artifacts"


def alpha_ref(repo, monkeypatch, text):
    monkeypatch.chdir(repo.path)
    path = repo.record_path(ALPHA_ID)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return facts.active_task(repo.path, ARTIFACTS)


# ---- R9 ---------------------------------------------------------------------------------------

def test_r9_done_refuses_a_record_without_a_status_line(repo, home, make_record, monkeypatch):
    text = make_record().replace("status: open\n", "")
    ref = alpha_ref(repo, monkeypatch, text)
    verdict = checks.done(ref)
    assert not verdict.ok and "status" in verdict.message
    assert facts.read() == []
    assert repo.record_path(ALPHA_ID).read_text() == text
