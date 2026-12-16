"""Exercise the CI decisions using disposable Git history, without GitHub access."""
import itertools
from pathlib import Path
import subprocess
import tempfile
import unittest

import ci


class ScopeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "CI fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.guide = self.write("docs/user-guide/usage.md")
        self.write("docs/dev-guide/commands-reference.md")
        self.write("plugins/pd/skills/example/SKILL.md")
        self.write("plugins/pd/.claude-plugin/plugin.json")
        self.write("docs/technical/a\nb.md")
        self.write("README.md")
        self.write("CHANGELOG.md")
        self.base = self.commit()

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root).strip().decode()

    def write(self, name, value="initial"):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value)
        return path

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def scope(self, event="pull_request", branch="docs/clarify"):
        return ci.scope(event, branch, self.base, self.root)

    def test_missing_parent_and_empty_diff_both_require_full(self):
        self.assertEqual(self.scope(), "full")
        self.git("commit", "--allow-empty", "-qm", "empty comparison")
        self.assertEqual(self.git("rev-parse", "HEAD^1"), self.base)
        self.assertEqual(self.git("diff", "--raw", self.base, "HEAD"), "")
        self.assertEqual(self.scope(), "full")

    def test_short_route_requires_a_known_guide_edit_on_a_non_release_pr(self):
        self.guide.write_text("revised")
        self.write("docs/dev-guide/commands-reference.md", "revised")
        self.commit()
        self.assertEqual(self.scope(), "guides")
        for event, branch in (("push", ""), ("workflow_dispatch", "test"),
                              ("pull_request", "release/v10.0.0"), ("pull_request", "")):
            self.assertEqual(self.scope(event, branch), "full")
        for missing in ("", "0" * 40):
            self.assertEqual(ci.scope("pull_request", "topic", missing, self.root), "full")

    def test_unknown_mixed_or_executable_inputs_get_every_test(self):
        for name in ("plugins/pd/skills/example/SKILL.md", "plugins/pd/.claude-plugin/plugin.json",
                     "CHANGELOG.md", "docs/technical/a\nb.md", ".github/workflows/ci.yml",
                     "docs/workflow-principles.md", "docs/dev-guide/new.md"):
            with self.subTest(name=name):
                self.write(name, "changed")
                self.guide.write_text(name)
                self.commit()
                self.assertEqual(self.scope(), "full")
                self.base = self.git("rev-parse", "HEAD")

    def test_deletion_rename_and_mode_change_require_full(self):
        self.guide.chmod(0o755)
        self.commit()
        self.assertEqual(self.scope(), "full")
        self.base = self.git("rev-parse", "HEAD")
        self.guide.rename(self.root / "docs/user-guide/renamed.md")
        self.commit()
        self.assertEqual(self.scope(), "full")
        self.base = self.git("rev-parse", "HEAD")
        (self.root / "README.md").unlink()
        self.commit()
        self.assertEqual(self.scope(), "full")


class GateTests(unittest.TestCase):
    def test_only_explicit_success_accepts_the_expected_work(self):
        results = ("success", "failure", "skipped", "cancelled", "")
        for checks, tests in itertools.product(results, repeat=2):
            for event in ("pull_request", "push"):
                self.assertEqual(ci.accept(event, "topic", "full", checks, tests),
                                 checks == tests == "success")
                self.assertEqual(ci.accept(event, "topic", "guides", checks, tests),
                                 event == "pull_request" and checks == "success" and tests == "skipped")
                self.assertFalse(ci.accept(event, "topic", "", checks, tests))
                self.assertFalse(ci.accept(event, "release/v9.0.1", "guides", checks, tests))

    def test_groups_have_a_default_and_keep_campaign_fixtures_together(self):
        self.assertEqual(ci.group("new/test_future.py::test_future"), "core")
        self.assertEqual(ci.group("floor/tests/test_floor_standalone.py::test_c1_copy_passes_alone"), "floor")
        self.assertEqual(ci.group("scripts/test_registration_docs.py::test_new"), "checks")
        harness = "scripts/test_method_probe_harness.py::"
        for name in ("test_c21_binding_failure_survives_actual_executable_changes_and_new_profile",
                     "test_c22_third_distinct_revision_caps_and_only_consumed_independent_operation_admits"):
            self.assertEqual(ci.group(harness + name), "probes")
        self.assertEqual(ci.group(harness + "test_prospective_admission_preserves_history_and_surfaces_a_fresh_failure"),
                         "history")

    def test_incomplete_or_duplicated_partitions_fail(self):
        ids = ["new/test_future.py::test_future", "scripts/test_registration_docs.py::test_c1"]
        with self.assertRaisesRegex(ValueError, "empty"):
            ci.partition(ids)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            ci.partition(ids + ids)

    def test_new_tests_are_included_and_collection_order_does_not_matter(self):
        ids = ["scripts/test_registration_docs.py::test_docs", "floor/tests/test_new.py::test_new",
               "future/test_extension.py::test_extension", "scripts/test_method_probe_harness.py::test_new",
               "scripts/test_method_probe_harness.py::test_prospective_admission_preserves_history_and_surfaces_a_fresh_failure"]
        groups = ci.partition(ids)
        self.assertCountEqual(itertools.chain.from_iterable(groups.values()), ids)
        self.assertEqual(len(groups), 5)
        self.assertEqual(ci.digest(groups), ci.digest(ci.partition(ids[::-1])))
        self.assertNotEqual(ci.digest(groups), ci.digest(ci.partition(ids + ["test_more.py::test_more"])))


if __name__ == "__main__":
    unittest.main()
