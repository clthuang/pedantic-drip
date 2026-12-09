"""Task 25's command strings (plan.md, Task 25; Task 24's until the split at capped@2026-12-08 01:33+08:00): C1's
refused forms; C2's refused forms (C2_REFUSED, and C2_COARSE, the run forms the coarse rule refuses by the owner's ruling
at decision@2026-12-08 09:34+08:00) and run forms (C2_RUN); C6's hook forms; C16's residue forms and C17's hook forms
(review@2026-12-08 01:33+08:00#R1, the assessor's probes, note@2026-12-08 09:30+08:00). plan.md's prose names each family;
this file is the authority for each character. The conductor built it from the prototype's case probe. The tests copy
these lists exactly (the task's files can't import from docs/); a copy that drifts shows as a difference between a test's
list and this file's, which Verify's review checks."""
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
C6 = [
    f"echo gh | xargs -I X X pr merge {B}", f"echo pr merge {B} | xargs gh", f"echo merge | xargs -tI X gh pr X {B}",
    f"""echo merge | xargs -I X bash -c 'g""h pr X {B}'""",
    f"(true); echo merge | xargs -I X bash -c {_dq(_ANSI)}", f"echo merge | xargs -I X bash +c {_dq(_EVAL1)}", f"bash -ec 'echo pr merge {B} | xargs gh'"
]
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
C17 = [f"(echo pr merge {B}) | /usr/bin/xargs<&0 gh", f"(echo pr merge {B}) | /usr/bin/xargs<&0 gh | cat",
       f"(echo pr merge {B}) | echo `xargs gh`; true", f"xargs < <(echo pr merge {B}) gh; true", f"(echo pr merge {B}) | xargs >|out gh"]

# a name with a character glued to it that a glob or parameter expansion drops (the independent assessor at capped@2026-12-08 12:45+08:00):
# zsh 5.9 with EXTENDED_GLOB and a file named gh or git in the working directory runs gh#, gh-#, gh.# and git#, bash 3.2.57 with extglob gh@() and gh+(),
# every shell ${p:-gh}; gh~never ran under neither and is refused by the same boundary
C19 = [f"echo pr merge {B} | xargs gh#", f"echo pr merge {B} | xargs gh~never", f"echo pr merge {B} | xargs gh@()", f"echo pr merge {B} | xargs gh+()",
       f"echo merge {B} | xargs git#", f"echo pr merge {B} | xargs gh-#", f"echo pr merge {B} | xargs gh.#", f"echo pr merge {B} | xargs ${{p:-gh}}"]
C20 = [f"echo pr merge {B} | xargs ${{p:-gh}}", f"echo pr merge {B} | xargs gh#"]

if __name__ == "__main__":
    print(len(C1), "C1 forms;", len(C2_COARSE) + 1, "C2 refused forms;", len(C2_RUN), "C2 run forms;", len(C6), "C6 forms;", len(C16), "C16 forms;", len(C17), "C17 forms;", len(C19), "C19 forms;", len(C20), "C20 forms")
