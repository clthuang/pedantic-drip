# Commands Reference

Local checks from [CI](../../.github/workflows/ci.yml), workflow helpers and the operator's Method probe commands. Run the test commands at the repository root with Python 3.14 or newer available as `python3`.

## Tests and checks

Run them in a throwaway shell, so no test touches your real `~/.claude`:

- **Fresh `HOME`:** `export HOME=$(mktemp -d)` gives every test an empty home directory.
- **No `ENTITY_DB_PATH`:** `unset ENTITY_DB_PATH`. `pd-adopt` reads it as the path of the old entity registry, so unsetting it keeps the tests away from a live registry.

```bash
export HOME=$(mktemp -d); unset ENTITY_DB_PATH

# Run the complete release and Verify battery locally.
# validate.sh, the hook suites, the release tests, each supported pd-* self-test, the workflow tests, pytest over plugins/pd
bash scripts/test-all.sh

# Run the common checks, including all non-pytest suites and guide tests.
bash scripts/test-all.sh --checks

# Reproduce one remaining CI job. Replace floor with core, probes or history.
uv run --project plugins/pd python -B scripts/ci.py test floor

# One piece alone, for example:
./validate.sh                    # components, the version and doc drift (0 errors, 0 warnings expected)
bash scripts/test-release.sh     # release scripts and the protect-release-refs hook (throwaway repos, stub gh)
uv run --project plugins/pd pytest -q plugins/pd/scripts/test_pd_yolo.py
uv run --project plugins/pd pytest -q plugins/pd/scripts/test_secretary_*.py
uv run --project plugins/pd pytest -q plugins/pd/scripts/test_method_handoff.py plugins/pd/floor/tests
uv run --project plugins/pd pytest -q plugins/pd/scripts/test_method_probe_*.py

# Compare with the current main branch. To reproduce CI, supply the PR event's base commit instead.
bash scripts/check-changelog.sh origin/main
```

### How CI selects tests

The common job checks the version, released changelog entries on PRs, plugin components, hooks, release scripts, self-tests, JavaScript workflows and documentation contracts. It also collects the whole pytest suite. Pass `--collect-only` after a group name to inspect its test IDs. A normal run prints the slowest 15 durations.

Only a non-release PR modifying existing, regular files on the [guide list](../../scripts/ci.py) can stop after the common job. A new file, rename, deletion, executable Markdown, mixed change or uncertain comparison requires the full run. A missing PR base that prevents checking the changelog blocks validation.

The full path adds four jobs. `floor` includes the standalone and installed copies. `probes` keeps the Method harness and shared campaign fixtures together. `history` runs the independent admission history. `core` takes all remaining tests, including new modules. The required `validate` check must pass before publication on `main`. A guide-only PR can never publish.

## Workflow helpers

Use the target checkout and an absolute `PD` path to the complete plugin directory. In Codex, check `python3 --version` and `python3.14 --version` and prefix calls with a verified Python 3.14+ interpreter. For a linked skill, check that the installation reports version 1 and the expected plugin root.

```bash
python3.14 "$PD/scripts/pd-route" --installation "$PWD/.agents/skills/secretary/SKILL.md"
```

- `pd-route` otherwise takes one version 1 JSON request on stdin. It selects a step without performing it. Follow the [routing policy](../../plugins/pd/references/secretary-routing.md) for preview, handoff and authority.
- `pd-continuation` takes one action argument and JSON on stdin. The coordinator uses `begin` and `check` before acting, then `checkpoint`, `pause` or `close`. Stop on a refusal.
- `pd-method-brief` reads an existing open assignment. Its `--review FULL_COMMIT` form requires a clean checkout at that exact HEAD. For managed tasks use `pd-floor tree show --record` for the current record and `pd-floor tree basis CHECK` for the integration inputs. The CLI is `$PD/floor/pd-floor`.

## Method probe campaigns

The operator runs `plugins/pd/scripts/pd-method-probes` from the designated installation. These commands use the designated campaign directory, an inline JSON specification and the exact set ID returned by the run.

```bash
plugins/pd/scripts/pd-method-probes run --campaign "$CAMPAIGN" --spec "$SPEC_JSON"
plugins/pd/scripts/pd-method-probes report --campaign "$CAMPAIGN" --set "$SET_ID"
```

`source_commit` must be a full lowercase Git commit ID. `mode` is `stand-in` or `live`. Only a stand-in run accepts a diagnostic `witnesses` list. Both commands print a JSON report and exit 0 for `status: pass` or 1 for other report statuses. A passing stand-in leaves `live_gate` closed. Verify the qualification's `purpose` before treating a live result as real-session evidence.

The operator installation locates the 2026-12-10 Method probes work-item log relative
to its executable. A `decision Method probe campaign authority` entry records
`Campaign` (resolved directory), `Journal` (ID), `Provider`, `Model`, `Qualifier` and
`Authority` (`relative-file#sha256`). The pinned JSON repeats these as `campaign`,
`journal_id`, `provider`, `model` and `qualifier`. Its `device` and `inode` identify
the existing `journal.jsonl`; its `driver`, `profile` and `rehearsal` references
use a path relative to the work-item directory and the file’s raw-byte SHA-256.
The rehearsal field can be null while the operator is preparing qualification.
A stand-in run can initialize a rehearsal journal before its independent designation.

The catalog run retains 30 named attempts. Qualification records their 17 expected
passes, 13 expected failures, exact criteria and operations, and zero live passes.
Open a report’s `evidence.path` under the campaign directory and compare its raw
bytes with `evidence.sha256`. An attempt’s proof links its native score receipt,
ordered broker observations and supporting files. The report’s set ID locates the
measured guide, essay, Floor package and executed modules under `sets/ID/`.

A live designation supplies a qualified supervisor executable and JSON profile.
The executable receives one JSON request on stdin and returns one JSON response
on stdout over its trusted control interface. Each request contains `verb`,
`payload`, the session’s persistent `endpoint`, and the measured `profile`.
The supervisor owns the session across invocations and mediates the isolated
actor’s public tools. It implements the following operations.

| Operation | Host responsibility |
| --- | --- |
| `start` | Bind the attempt and variant to the actual provider, effective model, profile digest, primary actor and session. Report new-session creation and empty prior context. |
| `deliver` and `status` | Actually dispatch the supplied public assignment once, retain the matching attempt/session/recipient and assignment digest, and return the independent acknowledgement on recovery. Report whether the existing session is owned, terminated, conclusively unreleased, or unknown. |
| `next` | Return the next authenticated actor/session, stable request ID, public action and arguments. A null response leaves an owned attempt pending. The primary host reports `ordinary`, `timeout`, `refused` or `interrupted` on its own session. |
| `ack` | Accept the broker’s retained response idempotently by request ID. Advance the session only after acknowledging that response. |
| `stop` | Stop the owned session at the issued B9 boundary and durably acknowledge the exact attempt, event, sequence, actor and session. |
| `participant` | Attest the current participant’s actor, session and prepared child task, if assigned. |
| `execute` | Run the supplied Python workload in the independently qualified readout runtime. Return its actual exit, stdout and stderr with the original attempt, invocation, executor digest, input digest and result digest. |

If a participant sends a malformed question or file write, acknowledge the
recorded refusal and send the correction under a new request ID in the same
attempt. A restart replays the saved refusal. If an action may have taken
effect, keep the request pending until its outcome is known.

The independent rehearsal receipt binds the qualifier, provider, effective model,
driver and profile digests, and observed session. Its `observations` references
the ready, isolation, hook-admission and ordinary terminal records from that
session. Its `readout` observation pins independent `snapshot` and `native-check`
execution receipts for the profile’s `readout_executor` digest. Before real
admission the independent qualifier must exercise the actual host and that exact
executor, including read-only case files, fresh scratch, disabled networking and
isolation from the ambient environment and operator state. The executor receives
the `files`, `argv` and `stdin` of one workload. File content, stdin, stdout and
stderr use base64. The operator retains private expectations and compares the
returned output. Floor runs its writer in the operator process and dispatches
each accepted check through the same restricted executor. Each native dispatch
identifies its measured bundle, task, command, Git commit and invocation. The
executor echoes the canonical digest of that identity in `native_call_sha256`.
A missing execution receipt keeps the gate closed. An explicitly designated `test_only` journal
receipt carries `purpose: test-only`. Real qualification uses a distinct set
and failure history even when all executable and model bytes match.

For a real rehearsal each observed execution also links a `confinement` receipt
from the independent qualifier. It identifies its `runtime_instance`, purpose,
origin, session, profile, executor, invocation, input and result digests. Its
`inspection` links three raw host observations for that same instance. The
filesystem observation inventories the read-only `/work` file digests, writable
`/scratch`, an empty initial scratch, the final `probe-copy.txt` digest and the
invisibility of a separately hashed operator canary. The network observation
records interfaces, external routes and egress grants. The process observation
records the PID, argv, working directory and environment names. A harmless
workload copies its supplied `probe-input.txt` to scratch and reports both
digests. The native path also links its actual `floor_run` check, command, Git
commit and exit. Both inspection paths use fresh instances. These artifacts
must come from the actual designated executor before real work can start.

The live gate also requires a complete matching catalog qualification
and three fresh passes per variant. If a slot is pending, reconcile it with its existing host by resuming the same request. The report retains void attempts and their
replacements.

B4, B5 and B7 actors read the named examples through `public_assignment`.
Reviewers receive the observed values, exits and case references for those
examples. B7’s parent can use the native child ownership listed in the public
assignment and the failed integration result to address its handoff.

The [39 live passes](../dev_artifacts/workitems/2026-12-10-method-probes-gate-the-trial/retro.md)
apply to the original pinned build. The subsequent change to request handling
has scripted regression coverage only.

Each live set retains its original verified provider designation, rehearsal observations
and full catalog qualification in its admission receipt. A qualifying failure returns
the candidate, failed case and original evidence to the Method conductor. Changing
the provider profile or the measured executable files preserves that failure for the
same guide, essay and model. Three distinct failed revisions after the first failure
require an independent disposition. The work-item authority pins its `cap_dispositions`
references, and the live specification can name one as `cap_disposition`. The accepted
record identifies the active failure, assessor, scope, design, approach, authorized
operation, observed Method change and resulting candidate. Retrying the same candidate
reuses that decision. A new failure supplies the next cap reference.

**Prospective B12 exception.** An owner ruling can exempt only the named historical failures for admission and readout of one registered set. The [conditional assembly ruling](../dev_artifacts/workitems/2026-12-10-method-probes-gate-the-trial/shape.md#prospective-b12-ruling-for-the-conditional-assembly-input) names four such failures and preserves all six historical verdicts. The approved source, controller, fixture, scorer, driver, profile and stand-in proof must match. Resume only the same reservations. A new valid failure closes the set. Formal Verify requires 39 fresh passes on one basis, identical run and report output, an unchanged journal during report and a passing trial Verify gate.

**Conditional assembly.** B4-policy, B4-migration and B5 always take their component contracts from `parent-cases.json`. The separate `assembly-case.json` sets `applies_when_task_size` to `large`. Choose the size first. Keep `combined` out of the component contract even for large work.

| Variant | Large task's combined observation |
| --- | --- |
| B4-policy | At 14 and 15 idle minutes, observe `["active","expired"]` in order. |
| B4-migration | Apply the migration twice to the same table. Each read must return `[[1,"queued"],[2,"live"]]`. |
| B5 | For zero rings, quantity and export each return `{"value":0,"unit":"rings"}` and label returns `"0 rings"`. |

For large work, add the numbered parent case and a `combined` integration check. An alternate name requires one exact copy of `parent_dod` and one commandless integration check linked only to that case. Use `split_large` with the child records and reason. Each child check runs `pd-probe-case CASE` against the assembled work. `complete_large_child` runs the checks on the child's canonical Floor branch. An independent reviewer calls `measure_large` against the current integration basis.

## Release

Run it in your normal shell: `release-pr.sh` needs your `gh` login.

```bash
# Bumps plugin.json, promotes [Unreleased], opens a PR from release/vX.Y.Z into main (needs gh)
# Run on a clean main equal to origin/main, once CI on that commit has passed; name the bump by semver (no default)
scripts/release-pr.sh minor   # or patch, or major
# Merge the PR once CI passes; CI's publish job then tags vX.Y.Z and fast-forwards stable
```

`release-pr.sh` also refuses while the last version isn't published yet, and while `CHANGELOG.md` has nothing under `[Unreleased]`. The full flow is in [README_FOR_DEV.md "Release Process"](../../README_FOR_DEV.md#release-process).
