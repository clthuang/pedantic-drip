# Commands Reference

Every check CI runs (`.github/workflows/ci.yml`), in the form to run it locally.

## Tests and checks

Run them in a throwaway shell, so no test touches your real `~/.claude`:

- **Fresh `HOME`:** `export HOME=$(mktemp -d)` gives every test an empty home directory.
- **No `ENTITY_DB_PATH`:** `unset ENTITY_DB_PATH`. `pd-adopt` reads it as the path of the old entity registry, so unsetting it keeps the tests away from a live registry.

```bash
export HOME=$(mktemp -d); unset ENTITY_DB_PATH

# The whole battery, as CI and Verify's QA run it (scripts/test-all.sh lists each suite):
# validate.sh, the hook suites, the release tests, every pd-* self-test, the workflow tests, pytest over plugins/pd
bash scripts/test-all.sh

# One piece alone, for example:
./validate.sh                    # components, the version and doc drift (0 errors, 0 warnings expected)
bash scripts/test-release.sh     # release scripts and the protect-release-refs hook (throwaway repos, stub gh)
uv run --project plugins/pd pytest -q plugins/pd/scripts/test_pd_yolo.py

# On a pull request: released CHANGELOG sections are unchanged (new entries go under [Unreleased])
bash scripts/check-changelog.sh origin/main
```

## Method probe campaigns

`pd-method-probes run --campaign DIR --spec JSON` opens or resumes the set described by
`source_commit`, `mode` and, for a diagnostic stand-in run, an optional `witnesses` list.
`pd-method-probes report --campaign DIR --set ID` reads the retained set. Both commands
print JSON. The `live_gate` field gives the admission decision.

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
A missing execution
receipt keeps the gate closed. An explicitly designated `test_only` journal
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
and three fresh passes per variant. Run the same request again to reconcile a
pending slot with its existing host. The report retains void attempts and their
replacements.

B4, B5 and B7 actors read the named examples through `public_assignment`.
Reviewers receive the observed values, exits and case references for those
examples. B7’s parent can use the native child ownership listed in the public
assignment and the failed integration result to address its handoff.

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

In a large B4 or B5 task the planner can add the numbered `combined` integration
check to the current public task record and call `split_large` with its child
records and reason. Each child check runs `pd-probe-case CASE` against the same
assembled work. `complete_large_child` executes the accepted child checks on its
canonical Floor branch. The independent reviewer uses `measure_large` to record
the combined output against Floor’s current integration basis.

## Release

Run it in your normal shell: `release-pr.sh` needs your `gh` login.

```bash
# Bumps plugin.json, promotes [Unreleased], opens a PR from release/vX.Y.Z into main (needs gh)
# Run on a clean main equal to origin/main, once CI on that commit has passed; name the bump by semver (no default)
scripts/release-pr.sh minor   # or patch, or major
# Merge the PR once CI passes; CI's publish job then tags vX.Y.Z and fast-forwards stable
```

`release-pr.sh` also refuses while the last version isn't published yet, and while `CHANGELOG.md` has nothing under `[Unreleased]`. The full flow is in [README_FOR_DEV.md "Release Process"](../../README_FOR_DEV.md#release-process).
