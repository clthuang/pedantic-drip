# CI benchmark for the v9.0.0 battery

## Decision and measurements set before implementation

Reduce waiting time while keeping the full release battery. Use the hosted macOS runner and Python 3.14 for tests so a platform switch cannot explain the difference. Keep `bash scripts/test-all.sh` as the local full run. Use the checked-in workflow for hosted timings, including any queue delay. Record elapsed time to the required `validate` check, summed job time, selected test counts and the slowest cases. Show the costs of parallel execution even when elapsed time falls.

### Before

The four successful GitHub runs that shipped [v9.0.0](https://github.com/clthuang/pedantic-drip/tree/996c4ced59c19832d9b95e083f1da773693f2874) each ran 2,629 Python tests and all other suites. The old workflow used the same serial test step for every change. These durations use the start and final success lines of that step, excluding setup and queue time.

| GitHub run | Serial test step |
| --- | ---: |
| [Feature PR](https://github.com/clthuang/pedantic-drip/actions/runs/49695675510/job/153080178889) | 2h 57m 32s |
| [Feature merge](https://github.com/clthuang/pedantic-drip/actions/runs/49720909509/job/153163967335) | 2h 13m 01s |
| [Release PR](https://github.com/clthuang/pedantic-drip/actions/runs/49740068561/job/153226371572) | 2h 33m 00s |
| [Release merge](https://github.com/clthuang/pedantic-drip/actions/runs/49765897563/job/153312112016) | 3h 07m 07s |

Median **2h 45m 16s**. The wide range makes small differences inconclusive.

### Acceptance checks

1. **Full run.** Target at most 90 minutes from workflow creation to a successful required check. Report actual elapsed time, queue time separately and the percentage saved against the median. Flag summed runner time above 125% of the median. Include new regression tests in the comparison.
2. **Guide edit.** Target at most 10 minutes for the common checks on a supported guide-only PR. Measure this job directly on GitHub. Time the guide-only route in a local Git fixture if a separate hosted guide PR is unavailable. Label the two measurements separately.
3. **Complete release coverage.** A release PR, any version change, all pushes to main and uncertain inputs must run the full suite. Only ordinary edits to known prose guides can take the short route. Check mixed edits, renames, deletions, unusual filenames, executable Markdown and a missing base. Preserve the changelog and version checks, the non-Python suites, nested Floor installations and every Method history case.
4. **Exact test membership.** Compare every Python test ID with an independent unfiltered collection. Each must appear in one group, including the original 2,629, any added tests and a synthetic future test. Check for missing, duplicate or empty groups. Isolate workers without splitting a shared campaign.
5. **Gate behavior.** Exercise successful, failed, cancelled, skipped and incomplete results. Only a successful full run on a push to main may publish. Preserve the required name `validate`, strict branch rules and release scripts. Never cancel a main or publishing run. Verify the submitted PR on GitHub without creating a version bump or publishing a release.

## Linux follow-up defined before switching runners

The [first hosted Mac attempt](https://github.com/clthuang/pedantic-drip/actions/runs/49807778109/attempts/1) passed the common checks and Method history. GitHub could not allocate the other three Mac runners. The required check failed. Keep that attempt separate from completed timings.

Use Linux for every GitHub job and keep local macOS support. Apply the same five checks and time limits. Also verify that the hosted common job exercises both Bash and Zsh, the four workers use the same Python 3.14 collection as the local Mac, and a guide-only change still passes locally. Report the result as the combined effect of scheduling and platform changes. Compare workflow creation through `validate` on both sides as well as against the original test-step median.
