"""Reading Bash command lines (shape.md CommandReading)."""
import os
import re
import shlex
import subprocess
from dataclasses import dataclass
from pathlib import Path

import facts


@dataclass
class Refused:
    part: str


@dataclass(frozen=True)
class LocalMerge:
    directory: str
    global_options: tuple[str, ...]
    operands: tuple[str, ...]


@dataclass(frozen=True)
class GitHubMerge:
    branch: str
    expected_heads: tuple[str, ...]
    explicitly_named: bool


# quoted operators are data: _prepare swaps them for these characters, _parse swaps them back in the words
QUOTED_OPERATORS = str.maketrans(";&|()<>", "\ue000\ue001\ue002\ue003\ue004\ue005\ue006")
UNQUOTED_OPERATORS = str.maketrans("\ue000\ue001\ue002\ue003\ue004\ue005\ue006", ";&|()<>")
DESCRIPTOR = re.compile("[0-9]+")  # ASCII only: str.isdigit() also accepts ² and ١, which the shell reads as file names
# _prepare puts this after a one-digit word touching < or >, which bash and zsh both read as a descriptor (`2>f`);
# they pass a spaced, quoted or escaped one as a word (`gh pr merge 12 >f` merges PR 12), and zsh a longer one (`12>f`)
DESCRIPTOR_MARK = "\x00"
SHELLS = {"bash", "sh", "zsh"}
PLAIN_READ_ONLY = set(": cd pushd popd ls cat head tail wc grep diff cut tr pwd echo printf test [ true false which stat jq".split())
FIND_WRITERS = {"-delete", "-exec", "-execdir", "-ok", "-okdir", "-fprint", "-fprint0", "-fprintf", "-fls"}
BRANCH_WRITERS = {"-d", "-D", "-m", "-M", "-c", "-C", "--delete", "--move", "--copy"}
GH_VALUE_FLAGS = {"-b", "--body", "-F", "--body-file", "-t", "--subject", "-A", "--author-email", "--match-head-commit"}
GIT_MERGE_VALUE_FLAGS = {"-m", "-s", "-X", "-F", "--into-name"}
# gh takes its flags before its subcommand words (cobra: `gh pr --squash=true merge`), so option words, each with at
# most one value, may stand between pr and merge; one match per gh that starts one, so occurrences can be counted
GH_MERGE_TEXT = re.compile(r"\b(?i:gh)\s+(?:(?!\b(?i:gh)\s).)*?\bpr\s+(?:-\S*\s+(?:[^-\s]\S*\s+)?)*merge\b")
# a merge shown to gh api, its flags before or after api: a REST merge path or merge_method, or the word mutation
# with merge or enqueue (mergePullRequest, mergeBranch, enablePullRequestAutoMerge, enqueuePullRequest); read
# across lines and past other gh words, since it counts nothing
GH_API_MERGE_TEXT = re.compile(
    r"\b(?i:gh)\s(?=.*?(?<![\w./-])api(?![\w./-]))"
    r"(?:(?=.*?(?:/(?i:merge(?:s|-upstream)?)(?![\w-])|(?<![\w-])(?i:merge_method)(?![\w-])))"
    r"|(?=.*?(?<![\w-])(?i:mutation)(?![\w-]))(?=.*?(?i:merge|enqueue)))", re.S)
# an unreadable call is refused only for these; a cd in it isn't judged (D6's stated limit)
SYMBOLIC_REF_READERS = {"-q", "--quiet", "--short", "--recurse", "--no-recurse"}
# `git`, then lazily any run of a value global with its value word or of another dash word (a value word is never
# the subcommand: the lookahead keeps a bare value global from also matching as a plain dash word)
_GIT_VALUE_GLOBAL_TEXT = r"(?:-C|-c|--config-env|--git-dir|--work-tree|--namespace|--attr-source|--shallow-file)"
GIT_GLOBALS_TEXT = (r"\b(?i:git)\s+(?:(?:" + _GIT_VALUE_GLOBAL_TEXT + r"\s+\S+|(?!" + _GIT_VALUE_GLOBAL_TEXT
                    + r"(?:\s|$))-\S*)\s+)*?")
TASK_CHANGE_TEXT = re.compile(GIT_GLOBALS_TEXT + r"(switch|checkout|symbolic-ref)\b")
GIT_MERGE_TEXT = re.compile(GIT_GLOBALS_TEXT + r"merge(?![\w-])")
# shlex joins adjacent operator characters into one token (`;>`, `>>|`); this splits them, longest operator first
OPERATOR = re.compile(r"&>>|&>\||>>\||>&\||<<<|<<-|&&|\|\||;;|\|&|>>|>\||&>|>&|<&|<>|<<|[;&|()<>]")


PLAIN_TEXT = re.compile(r"[A-Za-z0-9 _./:=@%+,|;&<>-]*")


def plain_exemption_text(command):
    """The raw, unpreprocessed text uses only plain characters: a necessary condition of every exemption."""
    return PLAIN_TEXT.fullmatch(command) is not None


def joined(command):
    """For the text matches: line continuations (backslash-newline) removed, so a split word still matches."""
    return command.replace("\\\n", "")


def _prepare(command):
    """Newlines outside quotes become `;`; None when a substitution can run outside single quotes."""
    out, quote, i, boundary = [], None, 0, True  # boundary: a word may start here, so a `#` is a comment
    expansions = 0  # open `${`: inside one a word-start `#` is data, not a comment
    digit_word = False  # the last character read is an unquoted, unescaped digit that began a word
    while i < len(command):
        c = command[i]
        if boundary and quote is None and not expansions and c == "#":  # a comment: nothing in it is read
            while i < len(command) and command[i] != "\n":
                i += 1
            continue
        if quote != "'" and c in "$<>":  # the shell joins lines first, so `$\<newline>(` still opens `$(`
            while command.startswith("\\\n", i + 1):
                command = command[:i + 1] + command[i + 3:]
        was_boundary, boundary = boundary, quote is None and c in " \t\n;&|()<>"
        after_digit, digit_word = digit_word, False
        if quote == "'":
            if c == "'":
                quote = None
        elif command.startswith("\\\n", i):  # a line continuation: bash joins the lines
            i += 2
            boundary, digit_word = was_boundary, after_digit
            continue
        elif c == "\\" and i + 1 < len(command):
            out.append(c)
            i += 1
            c = command[i]
        elif command.startswith("${", i):
            expansions += 1
            c, i = "${", i + 1  # the opening brace is not a nested one
        elif expansions and c in "'\"{":  # quotes or braces nested in an expansion (zsh nests braces): unreadable
            return None
        elif expansions and c == "}":
            expansions -= 1
        elif quote is None and command.startswith("$'", i):  # ANSI-C quoting closes differently: unreadable
            return None
        elif quote == '"':
            if c == '"':
                quote = None
            elif c == "`" or command.startswith("$(", i):
                return None
        elif c in "'\"":
            quote = c
        elif c == "`" or command.startswith(("$(", "<(", ">("), i):
            return None
        elif quote is None and c in "<>" and after_digit:
            out.append(DESCRIPTOR_MARK)
        elif quote is None and was_boundary and c in "0123456789":
            digit_word = True
        elif c == "\n":
            c = " ; "
        out.append(c.translate(QUOTED_OPERATORS) if quote and c != quote else c)
        i += 1
    return None if quote or expansions else "".join(out)


def _named(word):
    """The program a command's first word names: a path or another case still names it (macOS disks ignore case)."""
    return os.path.basename(word).lower()


def _script_of(words):
    """(script, runs in the calling shell) of an `eval` or `<shell> -c`; None for another command."""
    if os.path.basename(words[0]) in SHELLS and "-c" in words[1:-1]:
        return words[words.index("-c") + 1], False
    if words[0] == "eval":
        return " ".join(words[1:]), True
    return None


def _parse(command, nested=True, reading=None):
    """[(words, redirect targets)] for every simple command, or None when unreadable. reading: None for both readings of
    a digit word before a redirection (_read), False for d087d058's alone, True for the shells' alone."""
    text = _prepare(command)
    if text is None:
        return None
    lexer = shlex.shlex(text, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    lexer.commenters = ""
    try:
        tokens = [op for token in lexer
                  for op in (OPERATOR.findall(token) if token and set(token) <= set(";&|()<>") else [token])]
    except ValueError:
        return None
    commands = _read(tokens, kept_digits=bool(reading))
    if commands is None:
        return None
    shells = _read(tokens, kept_digits=True) if reading is None else commands
    if shells != commands:  # d087d058 set every digit word aside, the shells only a marked one: either reading's refusals stand
        commands += shells
    if not nested:
        return commands
    for words, _ in list(commands):
        script = _script_of(words)
        if script is not None:
            inner = _parse(script[0], reading=reading)
            if inner is None:
                return None
            commands += inner
    return commands


def _read(tokens, kept_digits):
    """[(words, redirect targets)] of _parse's tokens. A digit word before < or > is set aside: every one, as d087d058
    read it, or with kept_digits only the one _prepare marked, as bash and zsh read it."""
    commands, words, targets, i = [], [], [], 0
    while i <= len(tokens):
        token = tokens[i] if i < len(tokens) else ";"
        if token and set(token) <= set(";&|()"):
            if token in "()" or "(" in token or ")" in token:
                return None
            if words or targets:  # a redirection alone still writes: `:` stands for its missing command
                commands.append((words or [":"], targets))
            words, targets = [], []
        elif token and set(token) <= set("<>&|") and set(token) & set("<>"):  # a trailing | is a clobber redirection
            if "<<" in token or i + 1 >= len(tokens):
                return None
            if words and (words[-1].endswith(DESCRIPTOR_MARK) if kept_digits else DESCRIPTOR.fullmatch(words[-1].rstrip(DESCRIPTOR_MARK))):
                words.pop()
            target = tokens[i + 1].rstrip(DESCRIPTOR_MARK)  # a target is never a descriptor word (`2>& 1>f`)
            targets.append("/dev/null" if token.endswith("&") and (DESCRIPTOR.fullmatch(target) or target == "-")
                           else target.translate(UNQUOTED_OPERATORS))
            i += 1
        else:
            words.append(token.translate(UNQUOTED_OPERATORS))
        i += 1
    return commands


def simple_commands(command):
    parsed = _parse(command)
    return None if parsed is None else [words for words, _ in parsed]


GIT_VALUE_GLOBALS = {"-C", "-c", "--config-env", "--git-dir", "--work-tree", "--namespace", "--attr-source",
                     "--shallow-file"}  # each takes the next word as its value


def _git(words):
    """(subcommand, args) of a git command, after global options; None for another command."""
    if _named(words[0]) != "git":
        return None
    rest = words[1:]
    while rest and rest[0].startswith("-"):
        rest = rest[2:] if rest[0] in GIT_VALUE_GLOBALS else rest[1:]
    return (rest[0], rest[1:]) if rest else None


SAFE_GIT_GLOBALS = {"--no-pager", "-P", "--no-optional-locks", "--no-replace-objects", "--literal-pathspecs"}
MERGE_LOCATION_GIT_GLOBALS = SAFE_GIT_GLOBALS | {"-C", "-p", "--paginate"}
MERGE_DIRECTORY_PART = "merge: use a separate Bash call from the intended directory"


def _safe_git_globals(words):
    """True when every option before the subcommand only reads: -C <dir> or one of SAFE_GIT_GLOBALS."""
    rest = words[1:]
    while rest and rest[0].startswith("-"):
        if rest[0] == "-C":
            rest = rest[2:]
        elif rest[0] in SAFE_GIT_GLOBALS:
            rest = rest[1:]
        else:
            return False
    return True


def _positional(args):
    return [a for a in args if not a.startswith("-")]


def _words_read_only(words):
    name = words[0]
    if name in PLAIN_READ_ONLY or os.path.basename(name) == "pd-floor":
        return True
    if name == "rg":
        return not any(a.split("=")[0] in ("--pre", "--hostname-bin") for a in words)
    if name == "find":
        return not FIND_WRITERS & set(words)
    git = _git(words) if name == "git" else None  # an exemption takes git as written
    if git is None:
        return False
    sub, args = git
    if not _safe_git_globals(words):
        return False
    if sub == "fetch":  # git accepts any unambiguous prefix of a long option
        return not any(len(o) > 2 and "--upload-pack".startswith(o) for o in (a.split("=")[0] for a in args))
    if sub in ("status", "rev-parse", "ls-files", "merge-base", "remote", "switch"):
        return True
    if sub == "worktree":
        return bool(args) and args[0] in ("list", "add")
    if sub == "config":
        return "--get" in args or "--list" in args
    if sub in ("log", "diff", "show"):
        return not any(a.startswith("--output") for a in args)
    if sub == "symbolic-ref":  # -d deletes; an unlisted option (-m's value counts as a word) makes it a writer
        return len(_positional(args)) == 1 and all(a in SYMBOLIC_REF_READERS for a in args if a.startswith("-"))
    if sub == "checkout":
        return bool(args) and args[0] in ("-b", "-B")
    if sub == "branch":
        writers = [a for a in args if a in BRANCH_WRITERS or
                   (a.startswith("-") and not a.startswith("--") and set(a[1:]) & set("dDmMcC")) or
                   (len(a) > 2 and any(w.startswith(a.split("=")[0]) for w in ("--delete", "--move", "--copy")))]
        if not writers:
            return True
        return all(not w.startswith("--") and set(w) <= set("-mM") for w in writers) and len(_positional(args)) == 1
    return False


def read_only(command):
    parsed = _parse(command) if plain_exemption_text(command) else None
    if parsed is None:
        return False
    return all(_words_read_only(words) and all(t == "/dev/null" for t in targets) for words, targets in parsed)


def _words_change_task(words):
    if words[0] in ("cd", "pushd", "popd"):
        return True
    git = _git(words)
    if git is None:
        return False
    sub, args = git
    if sub in ("switch", "checkout"):
        return sub == "switch" or "--" not in args  # `git checkout [<tree-ish>] -- <path>...` restores files
    if sub == "symbolic-ref":  # words are counted, not parsed: an option's value counts as a word
        return len(_positional(args)) >= 2
    return sub == "branch" and _renames(args) and len(_positional(args)) >= 1


def _renames(args):
    """Whether a `git branch` option renames: -m or -M alone or clustered (-mf, -qm), or a --move prefix (--mo; --m is ambiguous)."""
    return any((a.startswith("--") and len(a) > 3 and "--move".startswith(a.split("=")[0]))
               or (a.startswith("-") and not a.startswith("--") and set(a[1:]) & set("mM")) for a in args)


def changes_task(command):
    parsed = _parse(command)
    return bool(parsed) and any(_words_change_task(words) for words, _ in parsed)


def _checked_out(directory):
    done = subprocess.run(["git", "-C", str(directory), "symbolic-ref", "-q", "HEAD"],
                          capture_output=True, text=True)
    ref = done.stdout.strip()
    return ref[len("refs/heads/"):] if ref.startswith("refs/heads/") else None


def _gh_pr_args(words):
    """(words after gh with -R/--repo set aside, whether one was set); `pr merge` is a merge when they start so."""
    args, i, rest = words[1:], 0, []
    repo_flag = False
    while i < len(args):
        a = args[i]
        if a == "--":
            rest.extend(args[i:])
            break
        if a in ("-R", "--repo") or a.startswith("--repo="):
            repo_flag = True
            i += 1 if "=" in a else 2
            continue
        if a in GH_VALUE_FLAGS and i + 1 < len(args):
            rest.extend(args[i:i + 2])
            i += 2
            continue
        rest.append(a)
        i += 1
    return rest, repo_flag


def _gh_merge(words, cwd):
    """The branch and expected heads of an existing plain `gh pr merge` form."""
    rest, repo_flag = _gh_pr_args(words)
    if rest[:2] != ["pr", "merge"]:
        return None
    if repo_flag:
        return Refused("merge: another repository")
    if cwd is None:
        return Refused(MERGE_DIRECTORY_PART)
    tail, positional, expected_heads, i = rest[2:], [], [], 0
    while i < len(tail):
        word = tail[i]
        if word == "--":
            positional.extend(tail[i + 1:])
            break
        if word.startswith("--match-head-commit="):
            expected_heads.append(word.partition("=")[2])
        if word in GH_VALUE_FLAGS:
            if word == "--match-head-commit" and i + 1 < len(tail):
                expected_heads.append(tail[i + 1])
            i += 1
        elif not word.startswith("-"):
            positional.append(word)
        i += 1
    if not positional:
        branch = _checked_out(cwd)
        return GitHubMerge(branch, tuple(expected_heads), False) if branch else Refused("merge: unreadable form")
    if positional[0].isdigit() or "://" in positional[0]:
        return Refused("merge: name the branch: gh pr merge <branch>")
    return GitHubMerge(positional[0], tuple(expected_heads), len(positional) == 1)


def _git_merge(words, cwd, repository):
    """Keep a local merge invocation together and verify the effective repository."""
    subcommand = _git(words)
    if subcommand is None or subcommand[0] != "merge":
        return None
    where = str(cwd) if cwd is not None else None
    rest, global_options = words[1:], []
    while rest and rest[0].startswith("-"):
        option = rest[0]
        global_options.append(option)
        if option == "-C":
            path = rest[1]
            if where is not None:
                where = os.path.join(where, path)
            elif os.path.isabs(path):
                where = path
        rest = rest[2:] if option in GIT_VALUE_GLOBALS else rest[1:]
    if where is None:
        return Refused(MERGE_DIRECTORY_PART)
    if repository is not None:
        try:
            effective = Path(facts.git_common_dir(where)).resolve(strict=True)
            caller = Path(facts.git_common_dir(repository)).resolve(strict=True)
        except (facts.Unreadable, OSError) as e:
            return Refused(f"merge: repository unreadable ({e})")
        if effective != caller:
            return Refused("merge: another repository")
    args, refs, i = subcommand[1], [], 0
    while i < len(args):
        if args[i] == "--":
            refs.extend(args[i + 1:])
            break
        if args[i] in GIT_MERGE_VALUE_FLAGS:
            i += 1
        elif not args[i].startswith("-"):
            refs.append(args[i])
        i += 1
    return LocalMerge(where, tuple(global_options), tuple(refs))


def singleton_merge_heads(candidate, base, *, checked_out=None):
    where = candidate.directory
    if checked_out is None:
        checked_out = _checked_out(where)
    if checked_out != base:
        return []
    remotes = {"origin"} | set(subprocess.run(["git", "-C", where, "remote"],
                                              capture_output=True, text=True).stdout.split())
    return [ref for ref in candidate.operands
            if ref != base and not any(ref == f"{remote}/{base}" for remote in remotes)]


# Text the parser can't read (a call that doesn't parse; for merges, also one that isn't plain) is read failing closed:
# a git or gh word with a task-change or merge word anywhere after it counts, found with quotes and backslashes
# dropped, unless that git's or gh's own words, read as written, are plain words, each ending at a space or a
# separator, that reach a subcommand outside the set under git's or gh's own option rules; a subcommand word that goes
# on past its plain start is known by that start, and clears only when no subcommand in the set begins with it.
_TASK_WORD = re.compile(r"\b(?:switch|checkout|symbolic-ref)\b"
                        r"|\bbranch\b.*?(?<![\w-])(?:-[A-Za-z]*[mM][A-Za-z]*|--mo(?:ve?)?)\b", re.S)
_MERGE_WORD = re.compile(r"\bmerge(?![\w-])")
_PR_MERGE_WORDS = re.compile(r"\bpr\b.*?\bmerge\b", re.S)
_PROGRAM = re.compile(r"(?i)(?<![\w.-])(git|gh)(?![\w.,/:=@%+~#-])")  # x.git, my-git and "git", are other words
_PLAIN_WORD = re.compile(r"[ \t]+([A-Za-z0-9_./:=@%+,~-]+)(?=[ \t;&|\n)]|$)")
_WORD_START = re.compile(r"[ \t]+([A-Za-z0-9_./:=@%+,~-]+)(?![A-Za-z0-9_./:=@%+,~<>-])")  # not 2> or x<: a redirection
_COMMAND_END = re.compile(r"[ \t]*(?:[;|\n)]|&(?!>)|$)")  # &> and &>> redirect


def _unquoted(command):
    """The text with quotes (also $'...', $"..."), backslashes and continuations dropped, and where each kept char stood."""
    kept, where, i = [], [], 0
    while i < len(command):
        if command.startswith("\\\n", i) or (command[i] == "$" and command[i + 1:i + 2] in ("'", '"')):
            i += 1 if command[i] == "$" else 2  # $'...' and $"..." quote too
            continue
        if command[i] not in "'\"\\":
            kept.append(command[i])
            where.append(i)
        i += 1
    return "".join(kept), where


def _plain_subcommand(command, end, program):
    """(subcommand, whole) for the plain words after the git or gh ending at command[:end]. A subcommand word that
    goes on past its plain start (a quote, a $, a glob) is known by that start only: whole is False. git's branch is
    read to the command's end ("branch-rename" for a rename); gh's is "pr <word>" or its first word. ("", True) when
    the command ends first; None when the words reach neither."""
    words = []
    while (m := _PLAIN_WORD.match(command, end) or _WORD_START.match(command, end)):
        whole = m.re is _PLAIN_WORD
        words.append(m.group(1))
        end = m.end()
        if program == "git":
            git = _git(["git"] + words)
            if git is None:
                continue  # an option or its value; after one that goes on, nothing more matches
            if not whole:
                return (git[0], False)
            if git[0] != "branch":
                return (git[0], True)
            while (m := _PLAIN_WORD.match(command, end)):
                words.append(m.group(1))
                end = m.end()
            if not _COMMAND_END.match(command, end):
                return None
            return ("branch-rename" if _renames(_git(["git"] + words)[1]) else "branch", True)
        rest, _ = _gh_pr_args(["gh"] + words)
        if rest and rest[0].startswith("-"):
            return None  # an option gh's rules here don't read
        if len(rest) == 1 and (rest[0] != "pr" or not whole):
            return (rest[0], whole)
        if len(rest) >= 2:
            return None if rest[1].startswith("-") else ("pr " + rest[1], whole)
    return ("", True) if _COMMAND_END.match(command, end) else None


def _shows(command, kind):
    bare, where = _unquoted(command)
    for m in _PROGRAM.finditer(bare):
        program, after, end = m.group(1).lower(), bare[m.end():], where[m.end() - 1] + 1
        if kind == "task" and program == "git" and _TASK_WORD.search(after):
            names = ("switch", "checkout", "symbolic-ref", "branch-rename")
        elif kind == "merge" and program == "git" and _MERGE_WORD.search(after):
            names = ("merge",)
        elif kind == "merge" and program == "gh" and _PR_MERGE_WORDS.search(after):
            names = ("pr merge",)
        else:
            continue
        read = _plain_subcommand(command, end, program)
        if read is None or (read[0] in names if read[1] else any(name.startswith(read[0]) for name in names)):
            return True
    return False


def shows_task_change(command):
    """True when text the parser can't read may change the task: what the unreadable-call rule refuses."""
    return bool(TASK_CHANGE_TEXT.search(command)) or _shows(command, "task")


_REPLACE = re.compile(r"(?<![\w.-])(?:-[0oprtx]*[IiJ]|--replace)")  # xargs's replace options, after its flag options (-tI)
# A word character on either side or a preceding period excludes a name match. A following period still counts.
_NAME_AFTER_XARGS = re.compile(r"(?i)(?<![\w.])(?:git|gh|(?:ba|c|da|k|tc|z)?sh)(?!\w)")


def _xargs_merges(text):
    """xargs completes the command after it from data, which may make it a merge (D7). All the text after the first
    xargs (any case, the rest of its own word included, so a character glued to the name parts nothing: {xargs,gh}),
    read with quotes, backslashes and continuations dropped but each $' mark kept where it stood, is searched: a git, gh
    or shell word, a $' mark, or a replace option with a merge word refuses. No subcommand is read, so no separator,
    redirection, substitution or later command can part an xargs from what it runs."""
    reading = _unquoted(text.replace("$'", " \0 '"))[0].replace("\0", "$'")
    found = re.search(r"(?i)xargs", reading)  # on the reading itself: a lowercased copy can change length (İ)
    if found is None:
        return False
    tail = " " + reading[found.end():]
    return ("$'" in tail or bool(_NAME_AFTER_XARGS.search(tail))
            or bool(_REPLACE.search(tail) and _MERGE_WORD.search(tail)))


def shows_merge(command):
    """True when unproven text may merge: what merges refuses as an unreadable form."""
    return (bool(GH_MERGE_TEXT.search(command) or GIT_MERGE_TEXT.search(command) or GH_API_MERGE_TEXT.search(command)
                 or GH_API_MERGE_TEXT.search(_unquoted(command)[0])) or _shows(command, "merge"))


def merges_only(command):
    """True when every command is a merge or read-only: what `merges` approved may then run without a task."""
    parsed = _parse(command, nested=False) if plain_exemption_text(command) else None
    is_merge = lambda w: (w[0] == "git" and (_git(w) or ("",))[0] == "merge" and _safe_git_globals(w)) or (w[0] == "gh" and _gh_pr_args(w)[0][:2] == ["pr", "merge"])
    return bool(parsed) and all((is_merge(w) or _words_read_only(w)) and all(t == "/dev/null" for t in ts)
                                for w, ts in parsed)


def _retains_merge_directory(words):
    # Unwrap builtin dispatch only for cwd tracking. Query options do not invoke their operand.
    while words and words[0] in ("builtin", "command"):
        dispatch, *words = words
        if dispatch == "command":
            while words and re.fullmatch(r"-p+", words[0]):
                words = words[1:]
        if words[:1] == ["--"]:
            words = words[1:]
    if not words:
        return True
    if words[0] == "cd":
        return words == ["cd", "."]
    return words[0] not in ("pushd", "popd", "eval", "source", ".")


def merge_candidates(command, cwd, *, repository=None):
    shown = lambda pattern, text: len(list(pattern.finditer(text)))
    top = _parse(command, nested=False)
    if (top is None or not plain_exemption_text(command)) and shows_merge(joined(command)):
        # outside plain text, or in text that doesn't parse, the parser can drop or move text: no read offsets a match
        return Refused("merge: unreadable form")
    if _xargs_merges(joined(command)):
        return Refused("merge: unreadable form")
    candidates = []
    directory = cwd
    for words, _ in top or []:
        # The command reader does not retain the shell conditions under which a directory change runs.
        if not _retains_merge_directory(words):
            directory = None
        found_gh = _gh_merge(words, directory) if _named(words[0]) == "gh" else None
        if isinstance(found_gh, Refused):
            return found_gh
        found_git = _git_merge(words, directory, repository) if _named(words[0]) == "git" else None
        if isinstance(found_git, Refused):
            return found_git
        if found_gh is not None:
            candidates.append(found_gh)
        if found_git is not None:
            candidates.append(found_git)
        # each command's own words are counted on their own: a read merge accounts for at most one occurrence there
        own = " ".join(words)
        if (shown(GH_MERGE_TEXT, own) > (found_gh is not None) or GH_API_MERGE_TEXT.search(own)
                or shown(GIT_MERGE_TEXT, own) > (found_git is not None)):
            return Refused("merge: unreadable form")
    return candidates


def merges(command, cwd, base):
    candidates = merge_candidates(command, cwd)
    if isinstance(candidates, Refused):
        return candidates
    heads = []
    for candidate in candidates:
        if isinstance(candidate, GitHubMerge):
            heads.append(candidate.branch)
        else:
            heads.extend(singleton_merge_heads(candidate, base))
    return heads
