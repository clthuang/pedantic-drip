"""Task 3: reading Bash command lines."""
import subprocess

import pytest

import shell

READ_ONLY_YES = [
    "ls -la", "git status --porcelain", "git log --oneline -3", "cat a | grep x",
    "git diff HEAD > /dev/null", "find . -name x", "pd-floor tokens", "/abs/dir/pd-floor done",
    "git switch workitem/x", "git checkout -b workitem/x", "git worktree add ../w -b workitem/x",
    "cd sub && ls", "git fetch origin", "git --no-pager -C . log", "rg --hyperlink-format=default x",
]
READ_ONLY_NO = [
    "sort -o out in", "sed -n 'w out' in", "git diff --output=out HEAD",
    "echo x > f", "echo x >> f", "echo x >| f", "echo x 2>| f", "echo x >>| f", "echo x &>| f", "echo x >&| f",
    "echo x;>f", "echo x |> f", "find . -delete", "find . -exec rm {} \\;", "rg --pre cat x",
    "git branch -D x", "python3 x.py", "touch f",
    "cat $(echo f)", "ls `pwd`", "diff <(ls) f", 'echo "x',
    "bash -c 'ls'",
    # Q30: an option that runs a program is not read-only
    "git fetch --upload-pack=touch b.py", "git fetch --upload-pack touch b.py", "git -C . fetch --upload-pack=mkdir x",
    "git fetch --upl=touch b.py", "rg --hostname-bin=./h x", "rg --hostname-bin ./h x", "git --exec-path=d fetch .",
    # Q35: git accepts a prefix of a long option
    "git branch --del --force x", "git branch --mov x", "git branch --cop a b", "git branch --m x",
]
CHANGES_YES = [
    "cd ../b", "git switch x", "git checkout x", "git symbolic-ref HEAD refs/heads/x",
    "git branch -m pd/2026-01-01-alpha/task-1", "bash -c 'git switch x'", 'sh -c "cd /tmp"',
    "zsh -c 'popd'", "eval 'pushd /tmp'",
]
CHANGES_NO = ["git symbolic-ref HEAD", "git status", "ls"]
ALPHA = "workitem/2026-01-01-alpha"


@pytest.mark.parametrize("command", READ_ONLY_YES)
def test_c1_read_only_true(command):
    assert shell.read_only(command) is True


@pytest.mark.parametrize("command", READ_ONLY_NO)
def test_c2_read_only_false(command):
    assert shell.read_only(command) is False


def test_c3_nested_scripts_are_read():
    found = shell.simple_commands("bash -c 'git switch b && python3 e.py'")
    assert ["git", "switch", "b"] in found and ["python3", "e.py"] in found
    assert ["touch", "f"] in shell.simple_commands("eval 'touch f'")


@pytest.mark.parametrize("command", CHANGES_YES)
def test_c4_changes_task_true(command):
    assert shell.changes_task(command) is True


@pytest.mark.parametrize("command", CHANGES_NO)
def test_c4_changes_task_false(command):
    assert shell.changes_task(command) is False


def test_clobber_redirection_is_a_write():
    assert shell._parse("echo x >| a.py") == [(["echo", "x"], ["a.py"])]
    assert shell.merges_only("gh pr merge workitem/2026-01-01-alpha >| a.py") is False


@pytest.mark.parametrize("operator", [">>|", "&>|", ">&|"])
def test_zsh_clobber_redirections_are_writes(operator):
    assert shell._parse(f"echo x {operator} a.py") == [(["echo", "x"], ["a.py"])]
    assert shell.merges_only(f"gh pr merge workitem/2026-01-01-alpha {operator} a.py") is False


def test_a_separator_joined_to_a_redirection_is_split():
    assert shell._parse("echo x;>a.py") == [(["echo", "x"], []), ([":"], ["a.py"])]
    assert shell._parse("echo x |> a.py") == [(["echo", "x"], []), ([":"], ["a.py"])]


def test_c4_branch_rename_read_only():
    assert shell.read_only("git branch -m pd/2026-01-01-alpha/task-1") is True
    assert shell.read_only("git branch -m a b") is False


@pytest.mark.parametrize("command", [f"gh pr merge {ALPHA} --squash", "gh pr merge"])
def test_c5_gh_names_branch(repo, command):
    assert shell.merges(command, repo.path, "main") == [ALPHA]


@pytest.mark.parametrize("command,part", [
    ("gh pr merge 42", "merge: name the branch: gh pr merge <branch>"),
    ("gh pr merge https://github.com/o/r/pull/42", "merge: name the branch: gh pr merge <branch>"),
    ("gh -R o/r pr merge b", "merge: another repository"),
    ("gh pr merge b --repo o/r", "merge: another repository"),
    ('bash -c "gh pr merge x"', "merge: unreadable form"),
    ('echo "git merge x"', "merge: unreadable form"),
])
def test_c5_refused(repo, command, part):
    assert shell.merges(command, repo.path, "main") == shell.Refused(part)


def test_c5_nothing_to_read(repo):
    assert shell.merges("ls", repo.path, "main") == []


def test_c6_git_merge_into_base(repo):
    subprocess.run(["git", "switch", "main"], cwd=repo.path, check=True, capture_output=True)
    assert shell.merges("git merge workitem/x", repo.path, "main") == ["workitem/x"]
    assert shell.merges(f"git -C {repo.path} merge origin/main workitem/x", repo.path, "main") == ["workitem/x"]
    subprocess.run(["git", "switch", ALPHA], cwd=repo.path, check=True, capture_output=True)
    assert shell.merges("git merge main", repo.path, "main") == []


@pytest.mark.parametrize("command", [
    "echo a # don't\necho x > f # it's",
    "echo $'\\'' > f #'",
    "echo x >& ²", "echo x >& ١", "echo x <& ²",
    "echo ${v:- #x} > f", "echo ${v:- #}; echo y > f",  # inside ${...} a word-start # is data, not a comment
    "echo a \\\n# don't\necho x > f # it's",  # a line continuation keeps the boundary before the comment
    "echo $\\\n{v:- #x} > f", "echo $\\\n'\\'' > f #'", 'echo "$\\\n(echo z > f)"',  # the shell joins before $
    "echo ${v:-{a} #x} > f",  # zsh nests the braces, bash doesn't: unreadable
    'echo ${v:-"}" #x} > f',  # a quote nested in an expansion: unreadable
])
def test_the_reader_never_grants_an_exemption_to_a_write_it_misreads(command):
    assert shell.read_only(command) is False
    assert shell.merges_only("gh pr merge workitem/2026-01-01-alpha\n" + command) is False


@pytest.mark.parametrize("command", ["echo x >&2", "echo x 2>&1", "echo x >&-", "cat <&0"])
def test_descriptor_duplications_stay_read_only(command):
    assert shell.read_only(command) is True


@pytest.mark.parametrize("command", ["ls # it's fine\nls", "ls ${HOME}", "echo ${v#x} # c", 'echo "${v:-x}"'])
def test_comments_and_expansions_are_no_longer_read_only(command):
    assert shell.read_only(command) is False


def test_an_unclosed_expansion_is_unreadable():
    assert shell.simple_commands("echo ${v") is None


def test_a_comment_is_not_a_command_and_hides_nothing():
    assert shell.simple_commands("echo a # don't\ngit switch b # it's") == [["echo", "a"], ["git", "switch", "b"]]
    assert shell._parse("echo a\\ #x > f") == [(["echo", "a #x"], ["f"])]  # an escaped space does not start a comment


def test_only_an_ascii_number_before_a_redirection_is_its_descriptor():
    assert shell._parse("echo ² > f") == [(["echo", "²"], ["f"])]
    assert shell._parse("echo 2> f") == [(["echo"], ["f"])]


PLAIN_YES = ["", "ls -la", "git status", "git log --oneline -3 | head -5", "echo x > /dev/null", "cat a.txt 2>&1",
             "git merge --no-ff workitem/2026-01-01-alpha"]
UNPLAIN_CHARACTERS = ['!', '"', '#', '$', "'", '(', ')', '*', '?', '[', '\\', ']', '^', '{', '}', '~', '`', '\t',
                      '\n', '\r', '\0', '\u00b2']
Q29_FORMS = ["echo $[ #PATH] > a.py", "echo $[ #PATH]; echo y > a.py", "echo $\\\n[ #x] > a.py"]
UNPLAIN_COMMANDS = [("ls a"[:k] + c + "ls a"[k:]) for c in UNPLAIN_CHARACTERS for k in (0, 2, 4)]


@pytest.mark.parametrize("command", PLAIN_YES)
def test_plain_exemption_text_accepts_plain_commands(command):
    assert shell.plain_exemption_text(command) is True


@pytest.mark.parametrize("command", UNPLAIN_COMMANDS + Q29_FORMS)
def test_plain_exemption_text_rejects_every_other_character(command):
    assert shell.plain_exemption_text(command) is False


def test_the_sample_holds_22_characters_at_three_places():
    assert len(UNPLAIN_CHARACTERS) == 22 and len(UNPLAIN_COMMANDS) == 66


@pytest.mark.parametrize("command", PLAIN_YES[1:6])
def test_plain_read_only_controls(command):
    assert shell.read_only(command) is True


def test_a_plain_merge_is_merges_only():
    assert shell.merges_only("git merge --no-ff workitem/2026-01-01-alpha") is True


MERGE = "git merge --no-ff workitem/2026-01-01-alpha"


@pytest.mark.parametrize("command", UNPLAIN_COMMANDS + Q29_FORMS
                         + [MERGE + sep + form for sep in (";", "\n") for form in Q29_FORMS])
def test_neither_classifier_grants_an_exemption_to_unplain_text(command):
    assert shell.read_only(command) is False
    assert shell.merges_only(command) is False


RENAME_ONE_ARG = ["-m", "-M", "--move", "--mov", "--mo", "-mf", "-fm", "-Mf", "-qm", "-m -f", "--quiet --mo"]
BETA = "workitem/2026-01-01-beta"


@pytest.mark.parametrize("options", RENAME_ONE_ARG)
def test_t17_c5_every_one_argument_rename_changes_the_task(options):
    assert shell.changes_task(f"git branch {options} {BETA}") is True


@pytest.mark.parametrize("command", [
    f"git branch -m {ALPHA} {BETA}", f"git branch --move {ALPHA} {BETA}"])
def test_t17_c5_a_two_argument_rename_changes_the_task(command):
    assert shell.changes_task(command) is True


@pytest.mark.parametrize("command", [
    f"git branch --m {BETA}", f"git branch -c {BETA}", f"git branch -C {BETA}", f"git branch --copy {BETA}",
    f"git branch -cf {BETA}", f"git branch -d {BETA}", "git branch"])
def test_t17_c5_other_branch_commands_change_no_task(command):
    assert shell.changes_task(command) is False


@pytest.mark.parametrize("command,expected", [
    (f"git branch --move {BETA}", False), (f"git branch -mf {BETA}", False),
    (f"git branch -m {ALPHA} {BETA}", False), (f"git branch -m {BETA}", True)])
def test_t17_c5_read_only_is_unchanged(command, expected):
    assert shell.read_only(command) is expected


# ---- Task 18: words are counted, not parsed, in git symbolic-ref and git branch renames -----------

SYMREF_TARGET = "refs/heads/workitem/2026-01-01-beta"


@pytest.mark.parametrize("words", [
    f"-m why HEAD {SYMREF_TARGET}", f"-mwhy HEAD {SYMREF_TARGET}", f"-qm why HEAD {SYMREF_TARGET}",
    f"-qmwhy HEAD {SYMREF_TARGET}", f"-mq HEAD {SYMREF_TARGET}", f"-m -x HEAD {SYMREF_TARGET}",
    f"HEAD {SYMREF_TARGET} -m why", f"-m why -- HEAD {SYMREF_TARGET}", "-m why HEAD"])
def test_t18_c1_symbolic_ref_with_two_words_changes_the_task(words):
    assert shell.changes_task(f"git symbolic-ref {words}") is True


@pytest.mark.parametrize("command", [
    f"git branch --sort refname -m {ALPHA} {BETA}", f"git branch --format x -m {BETA}"])
def test_t18_c1_branch_rename_counts_option_values_as_words(command):
    assert shell.changes_task(command) is True


@pytest.mark.parametrize("command", [
    "git symbolic-ref HEAD", "git symbolic-ref -q HEAD", "git branch --sort refname"])
def test_t18_c1_reads_change_no_task(command):
    assert shell.changes_task(command) is False


@pytest.mark.parametrize("option", ["-d", "--delete", "--de", "--d", "-qd", "-dq"])
def test_t18_c2_a_delete_option_makes_symbolic_ref_a_writer(option):
    assert shell.read_only(f"git symbolic-ref {option} refs/remotes/origin/HEAD") is False


@pytest.mark.parametrize("words", [
    "-m why HEAD", f"-m why HEAD {SYMREF_TARGET}", "-md HEAD", "-mwhy HEAD"])
def test_t18_c2_other_options_make_symbolic_ref_a_writer(words):
    assert shell.read_only(f"git symbolic-ref {words}") is False


@pytest.mark.parametrize("words", [
    "HEAD", "-q HEAD", "--quiet HEAD", "--short HEAD", "--recurse HEAD", "--no-recurse HEAD",
    "-q --short refs/remotes/origin/HEAD"])
def test_t18_c2_the_reading_form_is_read_only(words):
    assert shell.read_only(f"git symbolic-ref {words}") is True


# ---- Task 19: the subcommand behind git's value-taking global options ----------------------------

VALUE_GLOBALS = ["-c a.b=c", "--config-env a.b=HOME", "--git-dir .git", "--work-tree .", "--namespace n",
                 "--attr-source HEAD", "--shallow-file /dev/null", "-c a.b=c -C ."]
BETA = "workitem/2026-01-01-beta"


@pytest.mark.parametrize("option", VALUE_GLOBALS)
def test_t19_c1_a_value_global_does_not_hide_a_task_change(option):
    assert shell.changes_task(f"git {option} switch {BETA}") is True


@pytest.mark.parametrize("command", [
    f"git -c a.b=c symbolic-ref HEAD refs/heads/{BETA}", f"git --git-dir .git branch -m {BETA}"])
def test_t19_c1_a_value_global_does_not_hide_a_ref_move(command):
    assert shell.changes_task(command) is True


@pytest.mark.parametrize("command", ["git -c a.b=c status", "git --namespace n log", "git --namespace switch status"])
def test_t19_c1_a_value_global_before_a_reader_changes_no_task(command):
    assert shell.changes_task(command) is False


def test_t19_c1_the_value_word_is_no_merge():
    assert shell.merges_only("git --namespace merge status") is False


@pytest.mark.parametrize("command", ["git -c a.b=c status", "git --git-dir .git status", "git --work-tree . log"])
def test_t19_c1_a_value_global_is_not_read_only(command):
    assert shell.read_only(command) is False


@pytest.mark.parametrize("command", ["git -C . status", "git --no-pager log"])
def test_t19_c1_safe_globals_stay_read_only(command):
    assert shell.read_only(command) is True


# ---- Task 20: git's global options in merges_only and the text backstops; merge text outside plain text ----

BETA_BRANCH = "workitem/2026-01-01-beta"
NEWLINE_CONTINUATION = "\\\n"
GAMMA_BRANCH = "workitem/2026-01-01-gamma"


@pytest.mark.parametrize("command", [f"git -c core.hooksPath=/d merge {ALPHA}", f"git --git-dir .git merge {ALPHA}",
                                     f"git --namespace n merge {ALPHA}"])
def test_t20_c1_merges_only_refuses_a_merge_behind_an_unsafe_global(command):
    assert shell.merges_only(command) is False


@pytest.mark.parametrize("command", [f"git -C /m merge {ALPHA}", f"git --no-pager merge {ALPHA}",
                                     f"git -P -C /m merge {ALPHA}"])
def test_t20_c1_merges_only_admits_a_merge_behind_safe_globals(command):
    assert shell.merges_only(command) is True


@pytest.mark.parametrize("command", [
    "git -c merge.ff=false status", "git --namespace merge status",
    f"echo gh x; echo pr merge {ALPHA}", f"git -C repo; merge {ALPHA}", f"gh >pr merge {ALPHA}"])
def test_t20_c1_a_value_word_or_plain_never_run_text_reads_no_merge(tmp_path, command):
    assert shell.merges(command, tmp_path, "main") == []


@pytest.mark.parametrize("command", [
    f'bash -c "git -c a.b=c -C /m merge {ALPHA}"', f'bash -c "git --namespace -C -C /m merge {ALPHA}"',
    f'bash -c "git -C /m --no-pager merge {ALPHA}"',
    f'git --no-pager > /dev/null merge HEAD; bash -c "git -C /m merge {ALPHA}"',
    f'git > /dev/null merge HEAD; bash -c "git -C /m merge {ALPHA}"',
    f'gh "pr" merge {BETA_BRANCH}; bash -c "gh pr merge {ALPHA}"',
    f"git > /dev/null merge HEAD; echo {ALPHA} | xargs git -C /m merge",
    f"gh > /dev/null pr merge {BETA_BRANCH}; echo {ALPHA} | xargs gh pr merge",
    f"git status # git merge {ALPHA}",
    f"echo $[ #PATH]; git -C /m merge {ALPHA}",
    f"echo $[ #PATH]; git -C /m {NEWLINE_CONTINUATION}merge {ALPHA}",
    f"git > /dev/null merge HEAD; echo $[ #PATH]; git -C /m {NEWLINE_CONTINUATION}merge {ALPHA}",
    f': >"git merge {ALPHA}"',
    f"git {NEWLINE_CONTINUATION}merge {ALPHA}", f'git merge -m "merge alpha" {ALPHA}', f"git merge {ALPHA} # comment",
    f"git > /dev/null merge {BETA_BRANCH} # comment"])
def test_t20_c1_merge_text_outside_plain_text_or_beside_a_nested_one_is_refused(tmp_path, command):
    assert shell.merges(command, tmp_path, "main") == shell.Refused("merge: unreadable form")


@pytest.mark.parametrize("command, heads", [
    (f"git merge {BETA_BRANCH}", [BETA_BRANCH]), (f"git --no-pager merge {BETA_BRANCH}", [BETA_BRANCH]),
    (f"git merge --no-ff -m merge-b {BETA_BRANCH}", [BETA_BRANCH]), (f"git > /dev/null merge {BETA_BRANCH}", [BETA_BRANCH]),
    # the second head is gamma, not A: A is the checked-out base here, and a merge of base into itself is no head
    (f"git merge {BETA_BRANCH}; git merge {GAMMA_BRANCH}", [BETA_BRANCH, GAMMA_BRANCH]),
    (f"gh pr merge {BETA_BRANCH}", [BETA_BRANCH])])
def test_t20_c1_head_list_controls(repo, command, heads):
    base = repo.git("symbolic-ref", "--short", "HEAD").strip()
    assert shell.merges(command, repo.path, base) == heads


# ---- Task 21: unproven text read failing closed in the text backstops; git and gh by any spelling ----

TASK_CHANGE_SHOWN = [
    "git > /dev/null switch -q G", "git 2>/dev/null switch -q G", "git 2>&1 switch G", "git 0<x switch G",
    "git -C /m 3>x switch G", "git status>x; echo switch", "git &>> /dev/null switch -q G",
    "git {fd}> /dev/null switch -q G", "git -C x&>/dev/null switch G", "git -c 'x.y=a b' switch -q G",
    "git -c x=$(echo $(true)) switch -q G", "git --namespace -C -C /m checkout -q G",
    'git -C "/a b" symbolic-ref HEAD refs/heads/x', "git \\\nswitch G", 'git "switch" G', "git sw''itch G",
    "g''it switch G", "git s\\witch G", "git'' switch G", '"/usr/bin/git" switch G', "git`true` switch G",
    "git$x switch G", "git>/dev/null switch G", 'git sw"itch" G', "git sw$'itch' G", "g$'it' switch G",
    'git sw$"itch" G', "GIT > /dev/null switch -q G", 'run("git switch G")', "git branch -m G",
    "git -c a.b=c branch -m G", "git branch -qM x G", "git bra'nch' -m G", "git branch -m G 'x y'",
    "git -c 'merge.ff=false' status; git switch G", "x.git switch y # z",
    "cat <<'EOF'\nusing git\nswitch later\nEOF"]
TASK_CHANGE_NOT_SHOWN = [
    "git --namespace switch status", "git log -- switch.py", 'repo.git("switch", x)', '["git", "switch", "G"]',
    "subprocess.run(['git', '-C', d, 'checkout', b])", "git add plugins/pd/skills/finishing-branch",
    "git branch --show-current", "BR=$(git branch --show-current)",
    "git commit -F - <<'EOF'\nswitch the floor to the new branch\nEOF", "ls .git/hooks/post-checkout",
    "git; switch x", "echo $(git) switch", 'run("git status")  # switch', "git log --format=%h; echo checkout",
    "git -c a=b status &> /dev/null; echo switch"]
MERGE_SHOWN = [
    'bash -c "git -C /m > /dev/null merge A"', 'bash -c "git -c \'x.y=a b\' -C /m merge A"',
    'bash -c "git -C > /dev/null /m merge A"', 'bash -c "git -c a.b=c -C /m merge A"', 'eval "git -C /m merge A"',
    "echo $(git -C /m merge A)", 'git merge -m "merge alpha" A', "git \\\nmerge A", "git merge A # comment",
    'git merge "A"', '"git" merge A', "\\git merge A", "git me''rge A", 'g""it merge A', 'git -C x"y" merge A',
    "git me$'rge' A", 'bash -c "git -C /m 2>/dev/null merge A"', 'bash -c "Git -C /m 2>/dev/null merge A"',
    "git > /dev/null merge B # comment", "git -c 'merge.ff=false' status", 'git -C "$d" log | grep merge',
    "gh pr \\\nmerge A", 'gh "pr" merge B', "gh -R o/r pr merge B", "gh pr --repo o/r merge B",
    'gh pr me"rge" B', 'gh p"r" merge B', 'gh -R o/"r" pr merge B', 'bash -c "gh pr 2>&1 merge B"',
    'run(f"gh pr merge B")', "h, git merge, A", "gh global options before pr merge;"]
MERGE_NOT_SHOWN = [
    'git commit -m "fix merge conflict"', "git commit -F - <<'EOF'\nmerge: task 20\nEOF",
    'gh pr view 5 --json "mergeable"', 'git merge-base "a" b', 'git log --grep "x" # merge notes',
    "git -c merge.ff=false status # x", '["git", "merge", b]', 'run("gh pr view")  # merge',
    'run("git status")  # merge']


@pytest.mark.parametrize("command", TASK_CHANGE_SHOWN)
def test_t21_c1_shows_task_change_reads_unproven_text_failing_closed(command):
    assert shell.shows_task_change(command) is True


@pytest.mark.parametrize("command", TASK_CHANGE_NOT_SHOWN)
def test_t21_c1_shows_task_change_clears_what_git_cannot_run_as_a_task_change(command):
    assert shell.shows_task_change(command) is False


@pytest.mark.parametrize("command", MERGE_SHOWN)
def test_t21_c2_shows_merge_reads_unproven_text_failing_closed(command):
    assert shell.shows_merge(command) is True


@pytest.mark.parametrize("command", MERGE_NOT_SHOWN)
def test_t21_c2_shows_merge_clears_what_cannot_merge(command):
    assert shell.shows_merge(command) is False


def _git_path():
    import shutil
    return shutil.which("git")


def test_t21_c5_a_path_or_any_case_names_git_and_gh(repo):
    git_path = _git_path()
    for command in (f"{git_path} switch G", "GIT switch G", "Git checkout G"):
        assert shell.changes_task(command) is True, command
    assert shell.simple_commands("echo $'x'") is None
    for command in (f"{git_path} status", "GIT status"):
        assert shell.read_only(command) is False, command
    assert shell.read_only("git status") is True
    for command in (f"{git_path} merge A", "GIT merge A", "GH pr merge A"):
        assert shell.merges_only(command) is False, command
    assert shell.merges_only("git merge A") is True
    base = repo.git("symbolic-ref", "--short", "HEAD").strip()
    for command in ("GIT merge B", f"{git_path} merge B", "GH pr merge B"):
        assert shell.merges(command, repo.path, base) == ["B"], command
    for command in ("env GIT -C x merge A", "X=1 GIT -C x merge A", "env GH pr merge B",
                    "env gh --repo gh/r pr merge B", "env gh --repo GH/r pr merge B"):
        assert shell.merges(command, repo.path, base) == shell.Refused("merge: unreadable form"), command


# ---- Task 22: gh api merges, and gh's leading flags ----

BETA = "workitem/2026-01-01-beta"
Q = 'mutation { mergePullRequest(input: {pullRequestId: "x"}) { clientMutationId } }'
Q_LINES = '\nmutation {\n  mergePullRequest(input: {pullRequestId: "x"}) { clientMutationId }\n}'
API_PUT = "gh api -X PUT repos/o/r/pulls/5/merge"
T22_REFUSED = [
    API_PUT, f"gh api graphql -f query='{Q}'", f"gh api graphql -f query='{Q_LINES}'",
    f"gh api graphql -f query='{Q_LINES}' # c", "GH api repos/o/r/merges -f base=main -f head=x",
    "gh api -X POST repos/o/r/merge-upstream -f branch=main", 'gh api -X PUT "$U" -f merge_method=squash',
    "gh api -X PUT repos/o/r/pulls/5/MERGE", "env " + API_PUT, "X=1 gh api --method PUT repos/o/r/pulls/5/merge",
    "/opt/homebrew/bin/gh api -X PUT repos/o/r/pulls/5/merge", "echo x; gh api repos/o/r/pulls/5/merge -X PUT",
    f"bash -c '{API_PUT}'", API_PUT + " # c", 'gh "api" -X PUT repos/o/r/pulls/5/merge # c',
    "gh api -H 'X-From: gh cli' -X PUT repos/o/r/pulls/5/merge",
    "gh api -H 'X-From: gh cli' -X PUT repos/o/r/pulls/5/merge # c",
    "g''h api -X PUT repos/o/r/pulls/5/merge", "gh a''pi -X PUT repos/o/r/pulls/5/merge",
    "gh api -X PUT repos/o/r/pulls/5/mer''ge", "gh api -X PUT repos/o/r/pulls/5/mer''ge # c",
    'gh api -X PUT repos/o/r/pulls/5/"merge"', "gh api -X PUT 'repos/o/r/pulls/5/\"merge\"'",
    "gh api graphql -f query='mutation { enqueuePullRequest(input: {}) { clientMutationId } }'",
    "gh api graphql -F owner=o -f query='mutation { mergeBranch(input: {}) { clientMutationId } }'",
    "gh api graphql -f query='mutation($id: ID!) { enablePullRequestAutoMerge(input: {pullRequestId: $id}) "
    "{ clientMutationId } }' -F id=x",
    "gh -X PUT api repos/o/r/pulls/5/merge", "gh --method=PUT api repos/o/r/pulls/5/merge",
    "env gh -X PUT api repos/o/r/pulls/5/merge", 'gh -f merge_method=squash api -X PUT "$U"',
    'gh -X PUT "api" repos/o/r/pulls/5/merge # c', "gh -H 'X-From: gh cli' api -X PUT repos/o/r/pulls/5/merge",
    f"gh pr --squash=true merge {BETA}", f"gh pr -s=true merge {BETA}", f"gh pr --body x merge {BETA}",
    f"gh pr --delete-branch=false merge {BETA}", f"gh pr --squash=true merge {BETA} # c",
    "gh api graphql -f query='query { viewer { login } }' -f note='mutation merged'",
    "gh api repos/o/r/issues -f body='a mutation to merge'", "gh api repos/o/r/pulls/5/merge",
    "gh api user; echo /merge # c",
]
T22_READ = [
    "gh api repos/o/r/pulls/5", "gh api user", "gh api repos/o/r/pulls/5 --jq .mergeable",
    "gh api repos/o/r/pulls/5 --jq .merged", "gh api repos/o/r/commits/x --jq .merge_commit_sha",
    "gh api repos/o/r/pulls --jq '.[] | .merge_commit_sha'", "gh api repos/o/r --jq .allow_squash_merge",
    "gh api repos/o/r/branches/merge-train", "gh api repos/o/r/pulls/5 # merged?",
    "gh api repos/o/r/issues/5/comments -f body='ready to merge'",
    "gh api graphql -f query='query { repository(owner: \"o\", name: \"r\") { pullRequest(number: 5) "
    "{ mergeable merged } } }'",
    "gh api graphql -f query='query { repository(owner: \"o\", name: \"permutation\") { pullRequest(number: 5) "
    "{ mergeable } } }'",
    "gh api graphql -f query='mutation { addComment(input: {subjectId: \"x\", body: \"y\"}) "
    "{ clientMutationId } }'",
    "gh api user; echo /merge", "gh browse docs/api/merge", "echo gh api merge", "gh pr list --search 'api merge'",
    "gh pr list --search merge", "gh pr view 5 --json mergeable", "gh pr view 5 --json title -q .title",
    "gh pr list --json mergeStateStatus", "git log --oneline | grep merge", 'gh api -X PUT "$U"',
    "gh api graphql -F query=@merge.graphql", "gh api -X PATCH repos/o/r/git/refs/heads/main -f sha=x",
]


@pytest.mark.parametrize("command", T22_REFUSED)
def test_t22_c1_a_merge_shown_by_gh_text_is_unreadable(repo, command):
    assert shell.merges(command, repo.path, ALPHA) == shell.Refused("merge: unreadable form"), command


@pytest.mark.parametrize("command", T22_READ)
def test_t22_c2_gh_text_showing_no_merge_is_no_merge(repo, command):
    assert shell.merges(command, repo.path, ALPHA) == [], command


@pytest.mark.parametrize("command", [f"gh pr merge {BETA}", f"gh pr merge --squash {BETA}"])
def test_t22_c2_a_plain_pr_merge_names_its_branch(repo, command):
    assert shell.merges(command, repo.path, ALPHA) == [BETA], command


@pytest.mark.parametrize("command, shown", [
    ("x.gh api repos/o/r/pulls/5/merge", True),
    ("gh a''pi -X PUT repos/o/r/pulls/5/me''rge", True),
    ('gh -X PUT "api" repos/o/r/pulls/5/merge # c', True),
    ("gh api repos/o/r/pulls/5 --jq .mergeable # c", False),
    ("gh api graphql -f query='query { viewer { login } }' # c", False)])
def test_t22_c3_shows_merge_reads_the_joined_and_failed_closed_text(command, shown):
    assert shell.shows_merge(command) is shown, command


# Task 24: a digit word before a redirection is read both ways

@pytest.mark.parametrize("command,expected", [
    ("gh pr merge 12 >/dev/null", [["gh", "pr", "merge"], ["gh", "pr", "merge", "12"]]),
    ("gh pr merge 12>/dev/null", [["gh", "pr", "merge"], ["gh", "pr", "merge", "12"]]),
    ("echo a 2 >&1", [["echo", "a"], ["echo", "a", "2"]]),
    ('echo a "2">f', [["echo", "a"], ["echo", "a", "2"]]),
    ("echo a \\2>f", [["echo", "a"], ["echo", "a", "2"]]),
    ("echo a 1&>f", [["echo", "a"], ["echo", "a", "1"]]),
])
def test_t24_c3_both_readings_of_a_digit_word(command, expected):
    assert shell.simple_commands(command) == expected


@pytest.mark.parametrize("command,expected", [
    ("echo a 2>&1", [["echo", "a"]]),
    ("echo a 3<>f", [["echo", "a"]]),
    ("2>/dev/null git status", [["git", "status"]]),
    ("echo a x2>f", [["echo", "a", "x2"]]),
    ("echo a\\ 2>/dev/null", [["echo", "a 2"]]),
    ("echo a\\;2>/dev/null", [["echo", "a;2"]]),
])
def test_t24_c4_one_reading_controls(command, expected):
    assert shell.simple_commands(command) == expected


@pytest.mark.parametrize("command", ["git status 2>&1>/dev/null", "git status 2>& 1>/dev/null",
                                     "git status 2<& 1>/dev/null", "git status >& 1>/dev/null"])
def test_t24_c4_a_duplication_target_is_not_a_descriptor(command):
    assert shell.read_only(command) is True


@pytest.mark.parametrize("command", ["gh pr merge 12 >/dev/null", "gh pr merge 12>/dev/null"])
def test_t24_c5_a_merge_by_number_before_a_redirection_is_refused(repo, command):
    assert shell.merges(command, repo.path, "main") == shell.Refused("merge: name the branch: gh pr merge <branch>")


def test_t24_c5_git_merge_heads_of_both_readings(repo):
    heads = shell.merges("git merge workitem/2026-01-01-beta 2 >/dev/null", repo.path, ALPHA)
    assert "workitem/2026-01-01-beta" in heads and "2" in heads
    assert shell.merges("git merge workitem/2026-01-01-beta 2>/dev/null", repo.path, ALPHA) == ["workitem/2026-01-01-beta"]


# Task 25: the xargs rule (plan.md Task 25; command strings from probes/task24_cases.py)
B = "workitem/2026-01-01-beta"
C1 = [f"echo gh | xargs -I X X pr merge {B}", f"echo pr merge {B} | xargs gh", f"echo g | xargs -I X Xh pr merge {B}",
      f"echo merge {B} | xargs git", f"echo merge {B} | xargs -I add git add {B}", f"echo pr merge {B} | xargs env gh",
      f"echo merge {B} | xargs sh -c 'gh pr \"$@\"' _", "(echo x) | xargs -I X sh -c 'echo; gh pr X'", f"echo merge {B} | xargs gh pr",
      f"echo merge {B} | xargs git -C /m", f"(echo pr merge {B}) | x''args gh", f"bash -c 'echo pr merge {B} | xargs gh'",
      f"eval echo pr merge {B} \\| xargs gh", f"echo merge {B} | XARGS git",
      f"echo merge {B} | /usr/bin/xargs git", f"echo pr merge {B} | xargs -0 gh", f"echo merge | xargs -i git {{}} {B}",
      f"echo merge | xargs --replace git {{}} {B}", f"echo merge | xargs -tI X gh pr X {B}", f"echo merge | xargs -0I X gh pr X {B}",
      f"(true); bash -c 'echo pr merge {B}|xargs gh'",
      # a shell the runner starts unquotes its script again (review@2026-12-07 19:01+08:00#R9)
      f"""echo merge | xargs -I X bash -c 'g""h pr X {B}'""", f"""echo merge | xargs -I X sh -c 'g""it X {B}'""",
      f"""echo merge | xargs -I X bash -c 'g\\h pr X {B}'""", f"""echo merge | xargs -I X bash -lc "g''h pr X {B}" """.strip(),
      f"""echo gh | xargs -I X bash -c 'X pr me""rge {B}'""", f"""echo merge | xargs -I X bash -c "\\$'\\\\x67h' pr X {B}" """.strip(),
      f"""echo pr merge {B} | xargs sh -c 'g""h "$@"' _""",
]


def _escaped(text):
    """text as one more shell reading would need it: $ ' \\ " and blanks escaped."""
    return "".join("\\" + c if c in "$'\\\" " else c for c in text)


def _dq(text):
    """text as one double-quoted shell word."""
    return '"' + "".join("\\" + c if c in '$`"\\' else c for c in text) + '"'


# a shell named after xargs with a -c option is refused whatever its script holds (capped@2026-12-07 19:32+08:00):
# ANSI-C through the fallback for a call that doesn't parse, and one, two or three evals deep (review@2026-12-07 19:32+08:00#R11)
_ANSI = "$'\\x67h' pr X " + B
for _depth in range(4):
    _script = _ANSI
    for _ in range(_depth):
        _script = "eval " + _escaped(_script)
    for _prefix in (("(true); ",) if _depth == 0 else ("", "(true); ")):  # depth 0 without the prefix is R9's form above
        C1.append(f"{_prefix}echo merge | xargs -I X bash -c {_dq(_script)}")
C1 += [f"echo merge | xargs -I X sh -c {_dq('bash -c ' + _dq(_ANSI))}", "echo x | xargs sh -c 'echo x'",
       """echo x | xargs printf "$'x'" """.strip(), """echo x | xargs -I X printf 'g""h'"""]
# an option word holding c in any cluster, and every shell in macOS's /bin (the control review's R1, review@2026-12-07 21:08+08:00)
_EVAL1 = "eval " + _escaped(_ANSI)
C1 += [f"echo merge | xargs -I X {sh} {o} {_dq(_EVAL1)}" for sh, o in
       (("zsh -f", "-1c"), ("zsh -f", "-c1"), ("zsh -f", "-c-"), ("zsh", "-fc-"), ("bash", "+c"), ("sh", "+fc"))]
C1 += [f"echo merge | xargs -I X {sh} -c 'p=g; ${{p}}h pr X {B}'" for sh in ("dash", "ksh")]
C1 += [f"echo merge | xargs -I X {sh} -c 'set p=g; ${{p}}h pr X {B}'" for sh in ("csh", "/bin/tcsh")]
# a -- option holding c counts too (review@2026-12-07 21:39+08:00#R2, the owner's ruling): ksh runs --c=1's script; --norc is a false match
C1 += [f"echo merge | xargs -I X /bin/ksh --c=1 'p=g; ${{p}}h pr X {B}'", "echo x | xargs bash --norc script.sh"]
# any shell named after xargs, whatever follows it (review@2026-12-07 22:12+08:00#R3, the owner's ruling at decision@2026-12-07 23:05+08:00):
# ksh's -o c, a -c and script xargs's data supplies, and a shell with no option (data may supply one; refused by design)
C1 += [f"echo merge | xargs -I X /bin/ksh -o c 'p=g; ${{p}}h pr X {B}'", f"""echo "-c 'p=g; \\${{p}}h pr merge {B}'" | xargs sh""",
       "echo x | xargs sh", "echo x | xargs bash script.sh"]
# an xargs in text no parse reads (calvin's row 23, note@2026-12-07 23:43+08:00, the owner's ruling at decision@2026-12-07 23:43+08:00),
# and the readings calvin's rows 4, 6, 7 and 24 asked about, each refused by design
C1 += [f"{sh} 'echo pr merge {B} | xargs gh'" for sh in ("ksh -c", "dash -c", "csh -c", "bash -ec", "zsh -fc", "env bash -c")]
C1 += [f"echo x | xargs git log -i {B}", "echo x | xargs grep -l gh", "echo xargs gh", "echo x | xargs /usr/local/bin/ZSH"]
# ANSI-C after xargs in a call that doesn't parse (note@2026-12-08 00:05+08:00, decision@2026-12-08 00:05+08:00): the text runs read as written too
C1 += [f"echo pr merge {B} | xargs $'\\x67h'", f"echo merge | xargs -I X $'\\x67h' pr X {B}", 'eval "echo pr merge ' + B + ' | xargs \\$\'\\\\x67h\'"']
# the xargs name and the $' mark in one reading, a redirection ending a word (review@2026-12-08 00:27+08:00#R1, #R2; decision@2026-12-08 00:44+08:00)
C1 += [f"echo pr merge {B} | 'xargs' $'\\x67h'", f"echo pr merge {B} | x''args $'\\x67h'", f"ksh -c 'echo pr merge {B} | /usr/bin/xargs<&0 gh'"]
C2_RUN = ["git ls-files | xargs wc -l", "git ls-files | xargs grep -l merge", "echo x | xargs echo", "find . -name x -exec rm {} +",
          "echo x | xargs printf -c", "echo x | xargs ssh -c aes128-ctr host true", "echo x | xargs zshrc", "grep -v 'x$' f | xargs echo",
          f"parallel git ::: merge {B}", "find merge -exec git {} +"]  # the last two: d087d058's outcome, outside the xargs rule
# a git or gh word after xargs refuses whatever its subcommand (the coarse rule, decision@2026-12-08 09:34+08:00)
C2_COARSE = ["git ls-files | xargs git add", "echo 5 | xargs gh pr view", "git diff --name-only | xargs git checkout --",
             "git commit -m 'use xargs git add'", "echo b | xargs git branch -d 2>&1 | cat"]
C2_REFUSED = f"echo {B} | xargs git merge"
# an xargs a separator, redirection, substitution, continuation, comment, escape or quotes surround (review@2026-12-08 01:33+08:00#R1,
# the assessor's probes, candidate 14's trailing segments; each runs gh pr merge or git merge under a fake gh and git, bash 3.2.57 or zsh 5.9)
C16 = [f"echo pr merge {B} | /usr/bin/xargs<&0 $'\\x67h'", f"(echo pr merge {B}) | /usr/bin/xargs<&0 gh", f"(echo merge {B}) | /usr/bin/xargs<&0 git",
       f"""(echo "-c 'p=g; \\${{p}}h pr merge {B}'") | /usr/bin/xargs<&0 sh""",
       f"(echo pr merge {B}) | xargs <&0 gh", f"(echo pr merge {B}) | xargs &>out gh", f"(echo pr merge {B}) | xargs >|out gh",
       f"(echo pr merge {B}) | <&0 xargs gh", f"(echo pr merge {B}) | 2>/dev/null xargs gh", f"echo pr merge {B} | xa\\\nrgs gh",
       f"echo pr merge {B} | xargs gh # note", f"echo pr merge {B} | xargs \\\ngh", f"xargs gh <<EOF\npr merge {B}\nEOF",
       f"xargs gh < <(echo pr; echo merge {B})", f"xargs gh < <(echo pr\necho merge {B})", f"(echo pr merge {B}) | echo `xargs gh`",
       f"echo `echo pr merge {B} | xargs gh`", f"echo pr merge {B} | \\xargs gh", f"echo pr merge {B} | '/usr/bin/xargs' gh",
       f'echo pr merge {B} | "/usr/bin/xargs" gh', f"(echo pr merge {B}) | /usr/bin/xargs<&0 gh | cat", f"xargs < <(echo pr merge {B}) gh; true",
       f"(echo pr merge {B}) | echo `xargs gh`; true", f"(echo pr merge {B}) | {{ true&xargs gh; }}", f"echo gh | xargs -tI X env X pr merge {B}",
       # characters glued to the name (Task 25's review R1): zsh 5.9 runs the first two, bash 3.2.57 the other three
       f"(echo pr merge {B}) | {{xargs gh; }}", f"echo pr merge {B} | =xargs gh", f"echo pr merge {B} | {{xargs,}} gh",
       f"echo pr merge {B} | {{xargs,gh}}", f"echo pr merge {B} | XARGS gh",
       # text whose lowercase changes length before xargs (Task 25's re-review R1: U+0130 lowercases to two code points)
       f": \u0130\u0130; echo pr merge {B} | xargs gh",
       # a comma glued after the name (calvin's Task 25 cycle 2, row 28): brace expansion runs gh, git or sh; bash 3.2.57 and zsh 5.9 run the first four, bash the last
       f"echo pr merge {B} | xargs {{gh,}}", f"echo merge {B} | xargs {{gh,pr}}", f"echo merge {B} | xargs {{git,}}", f"echo {B} | xargs {{git,merge}}",
       f"""(echo "-c 'p=g; \\${{p}}h pr merge {B}'") | xargs {{sh,}}"""]
# a name with a character glued to it that a glob or parameter expansion drops (the independent assessor at capped@2026-12-08 12:45+08:00):
# zsh 5.9 with EXTENDED_GLOB and a file named gh or git in the working directory runs gh#, gh-#, gh.# and git#, bash 3.2.57 with extglob gh@() and gh+(),
# every shell ${p:-gh}; gh~never ran under neither and is refused by the same boundary
C19 = [f"echo pr merge {B} | xargs gh#", f"echo pr merge {B} | xargs gh~never", f"echo pr merge {B} | xargs gh@()", f"echo pr merge {B} | xargs gh+()",
       f"echo merge {B} | xargs git#", f"echo pr merge {B} | xargs gh-#", f"echo pr merge {B} | xargs gh.#", f"echo pr merge {B} | xargs ${{p:-gh}}"]


@pytest.mark.parametrize("command", C1)
def test_t25_c1_a_merge_xargs_completes_from_data_is_refused(repo, command):
    assert shell.merges(command, repo.path, ALPHA) == shell.Refused("merge: unreadable form"), command


def test_t25_c2_xargs_controls(repo):
    for command in [C2_REFUSED] + C2_COARSE:
        assert shell.merges(command, repo.path, ALPHA) == shell.Refused("merge: unreadable form"), command
    for command in C2_RUN:
        assert shell.merges(command, repo.path, ALPHA) == [], command


@pytest.mark.parametrize("command", C16)
def test_t25_c16_an_xargs_surrounded_by_syntax_is_refused(repo, command):
    assert shell.merges(command, repo.path, ALPHA) == shell.Refused("merge: unreadable form"), command


@pytest.mark.parametrize("command", C19)
def test_t25_c19_a_name_with_a_glued_character_is_refused(repo, command):
    assert shell.merges(command, repo.path, ALPHA) == shell.Refused("merge: unreadable form"), command
