// Syntax-check and stub-run pd's workflow scripts: meta as a module, the body as an async function.
// Run: node plugins/pd/workflows/tests/test-workflows.mjs (exits 1 on any failure).
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
const ROOT = new URL('../../../..', import.meta.url).pathname.replace(/\/$/, ''), OUT = mkdtempSync(join(tmpdir(), 'pd-wf-')) + '/'
const md = readFileSync(`${ROOT}/plugins/pd/references/workflow-results.md`, 'utf8')
const blocks = [...md.matchAll(/```json\n([\s\S]*?)```/g)].map(m => JSON.parse(m[1]))
const [every, impl, verify, fanout] = blocks
const keys = o => Object.keys(o).sort().join(',')
let fails = 0
const check = (ok, msg) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${msg}`); if (!ok) fails++ }

async function load(name) {
  const text = readFileSync(`${ROOT}/plugins/pd/workflows/${name}.js`, 'utf8')
  const end = text.indexOf('\n}\n') + 3
  writeFileSync(`${OUT}${name}.meta.mjs`, text.slice(0, end))
  const body = text.slice(end).replace(/^return /m, 'globalThis.__RESULT = RESULT; return ')
  writeFileSync(`${OUT}${name}.body.mjs`, `export default async function (args, agent, parallel, pipeline, budget, log, phase) {\n${body}\n}\n`)
  for (const f of ['meta', 'body']) execFileSync('node', ['--check', `${OUT}${name}.${f}.mjs`])
  check(true, `${name}: meta and body parse`)
  const meta = (await import(`${OUT}${name}.meta.mjs`)).meta
  return { meta, run: (await import(`${OUT}${name}.body.mjs`)).default }
}
function stubs(answer, perCall = 1000) {
  let spent = 0
  const calls = []
  const agent = async (prompt, opts) => { calls.push({ prompt, ...opts }); spent += perCall; return answer(opts.label, prompt, opts) }
  const parallel = thunks => Promise.all(thunks.map(t => t().catch(() => null)))
  const pipeline = (items, ...stages) => Promise.all(items.map(async (item, i) => {
    let r = item
    for (const s of stages) { try { r = await s(r, item, i) } catch { return null } }
    return r
  }))
  return { calls, args: [agent, parallel, pipeline, { total: null, spent: () => spent }, () => {}, () => {}] }
}
const phasesOk = (meta, calls) => calls.every(c => meta.phases.some(p => p.title === c.phase))

// implement-tasks: task 1 merges; task 2 fails its first merge, fix cycle 1 (no model), merges; task 3 fails three fix cycles.
{
  const { meta, run } = await load('implement-tasks')
  const merges = {}
  const IMPL = l => ({ branch: `pd/f/task-${l.split(':')[1]}`, head: 'h1', first_commit: 'c1', worktree: `/wt/${l}`, case_map: { C1: 't::a' }, error: 'none', report: '' })
  const answer = l => {
    if (l.startsWith('implement') || l.startsWith('fix')) return IMPL(l)
    const n = l.split(':')[1]; merges[n] = (merges[n] || 0) + 1
    const ok = n === '1' || (n === '2' && merges[n] === 2)
    return { status: ok ? 'merged' : 'failed', head: 'h2', proof: { first: 'fail', head: ok ? 'pass' : 'fail', greens: [], skipped: [] }, broke: [], flakes: [], reason: ok ? `runs of ${n}` : 'head fails' }
  }
  const t = (n, ps) => ({ n, title: `t${n}`, parallel_safe: ps, command: `cmd ${n}`, junit: `j${n}.xml`, green_only: null })
  const a = { workitem_id: 'f', shape: 's', plan: 'p', workflow_output_cap: 1e9, waves: [[t(1, true), t(2, true)], [t(3, false)], [t(4, false)]] }
  const s = stubs(answer)
  const r = await run(a, ...s.args)
  check(keys(r) === keys({ ...every, ...impl }) && keys(r) === keys(globalThis.__RESULT.properties), `implement-tasks: result fields equal workflow-results.md: ${keys(r)}`)
  check(keys(r.tasks[0]) === keys(impl.tasks[0]) && keys(r.tasks[0].proof) === keys(impl.tasks[0].proof)
    && keys(globalThis.__RESULT.properties.tasks.items.properties) === keys(impl.tasks[0]), 'implement-tasks: task fields equal')
  check(r.tasks.map(x => `${x.id}:${x.status}:${x.cycles}`).join(' ') === '1:merged:0 2:merged:1 3:failed:3', `implement-tasks: statuses ${r.tasks.map(x => `${x.id}:${x.status}:${x.cycles}`)}`)
  check(r.tasks.map(x => x.reason).join() === 'runs of 1,runs of 2,head fails', `implement-tasks: each row carries the merger's reason: ${r.tasks.map(x => x.reason)}`)
  check(!s.calls.some(c => c.label === 'implement:4'), 'implement-tasks: the run stops after a failed task')
  const p1 = s.calls.find(c => c.label === 'implement:1').prompt, f3 = s.calls.find(c => c.label === 'fix:3:1').prompt
  check(p1.includes('#### Task 1 in p.') && f3.includes('#### Task 3 in p.') && [p1, f3].every(p => p.includes('Read ## Plan above ### Wave 1 first') && !p.includes('undefined')),
    'implement-tasks: the implementer and the fixer read their task block, after the shared terms, from plan.md')
  const sx = stubs(answer)
  await run({ ...a, plan: null, waves: [[t(1, false)]] }, ...sx.args)
  check(sx.calls[0].prompt.includes('the task block in s ## Requirements (express mode)'), 'implement-tasks: express reads its task block from shape.md')
  const fixes = s.calls.filter(c => c.label.startsWith('fix:3:'))
  check(fixes.map(c => c.model || '-').join() === '-,opus,opus' && fixes.every(c => c.isolation === 'worktree'), 'implement-tasks: cycle 1 keeps the frontmatter model, 2 and 3 run opus')
  check(fixes[0].prompt.includes('git worktree remove --force /wt/implement:3') && fixes[0].prompt.includes('check out pd/f/task-3'), 'implement-tasks: a fix cycle removes the failed worktree and reuses the branch')
  check(s.calls.filter(c => c.label.startsWith('merge:')).every(c => c.agentType === 'pd:merger') && s.calls.find(c => c.label === 'merge:2').prompt.includes('"task":1'), 'implement-tasks: the merger re-runs earlier proofs')
  check(r.agents_used === s.calls.length && r.tokens === s.calls.length * 1000 && r.stopped === null && phasesOk(meta, s.calls), 'implement-tasks: agents_used, tokens, phases')
  const s2 = stubs(answer), r2 = await run({ ...a, workflow_output_cap: 2500 }, ...s2.args)
  check(r2.stopped === 'budget' && s2.calls.length === 3, `implement-tasks: the cap stops the run (${s2.calls.length} agents)`)
  const s3 = stubs(answer), r3 = await run({ ...a, waves: [[t(1, true), t(2, true)]], merged: [1], finished: [{ n: 2, branch: 'pd/f/task-2', head: 'h', first_commit: 'c', case_map: {} }] }, ...s3.args)
  check(!s3.calls.some(c => c.label.startsWith('implement')) && s3.calls[0].label === 'merge:2' && r3.tasks.map(x => x.id).join() === '2', 'implement-tasks: resume skips merged tasks and merges a finished one')
  const s4 = stubs(answer), g = { ...t(1, false), green_only: 'refactor' }
  await run({ ...a, waves: [[g]] }, ...s4.args)
  const [imp, mrg] = ['implement:1', 'merge:1'].map(l => s4.calls.find(c => c.label === l).prompt)
  check(!imp.includes('Commit the tests first') && imp.includes('green-only (refactor)') && mrg.includes('without --first')
    && mrg.replace(/`/g, '').includes('pd-proof run head') && !mrg.includes('run pd-proof head'),
    'implement-tasks: a green-only task gets no tests-first rule, and its merge runs pd-proof run head without --first')
}
// verify-change: codex fails twice, the Claude reviewer finds R1; QA fails; one fixer cycle fixes R1; QA passes.
{
  const { meta, run } = await load('verify-change')
  let qaRuns = 0
  const ISS = { id: 'R1', severity: 'blocker', category: 'c', file: 'a.py', line: 1, claim: 'x', evidence: 'y' }
  const answer = l => l.startsWith('review:codex') ? null
    : l === 'review:claude' ? { approved: false, stage: 'production', issues: [ISS], summary: '' }
    : l.startsWith('qa') ? (qaRuns++, { commit: 'h', ran: [{ command: 'pytest', result: qaRuns > 1 ? 'pass' : 'fail' }], gaps: [], issues: [], flakes: [] })
    : { fixes: [{ issue: 'R1', commit: 'f1', test: 't::a' }], rejections: [] }
  const s = stubs(answer)
  const r = await run({ workitem_id: 'f', base: 'b', shape: 's', plan: 'p', checklist: 'Stage: production\nc', stage: 'production', qa_battery: ['pytest'], log: 'docs/f/log.md', workflow_output_cap: 1e9 }, ...s.args)
  check(keys(r) === keys({ ...every, ...verify }) && keys(r) === keys(globalThis.__RESULT.properties), `verify-change: result fields equal: ${keys(r)}`)
  check(keys(r.qa) === keys(verify.qa) && keys(r.review) === keys(verify.review) && keys(r.fixes[0]) === keys(verify.fixes[0]), 'verify-change: qa, review and fixes fields equal')
  check(s.calls.map(c => c.label).join() === 'review:codex,qa:1,review:codex:retry,review:claude,fix:1,qa:2' && r.cycles === 1, `verify-change: codex, one retry, the Claude fallback, one cycle: ${s.calls.map(c => c.label)}`)
  check(s.calls[0].agentType === 'codex:codex-rescue' && s.calls[3].agentType === 'pd:code-quality-reviewer' && phasesOk(meta, s.calls), 'verify-change: agent types and phases')
  check(s.calls[0].prompt.includes('every run implement-tasks entry in docs/f/log.md') && !s.calls[0].prompt.includes('undefined'),
    'verify-change: the review prompt points at log.md for the case maps instead of carrying them inline (F7)')
  const noLog = await run({ workitem_id: 'f', base: 'b', shape: 's', plan: 'p', checklist: 'Stage: production\nc', stage: 'production', qa_battery: ['pytest'], workflow_output_cap: 1e9 }, ...stubs(answer).args).then(() => 'ran', e => e.message)
  check(noLog.includes('needs args.log'), `verify-change: refuses to start without args.log: ${noLog}`)
  const s2 = stubs(l => l.startsWith('review') ? { approved: false, stage: 'production', issues: [ISS], summary: '' } : l.startsWith('fix') ? { fixes: [], rejections: [] } : (qaRuns = 0, answer('qa')))
  const r2 = await run({ workitem_id: 'f', base: 'b', shape: 's', plan: 'p', checklist: 'Stage: production\nc', stage: 'production', qa_battery: ['pytest'], log: 'docs/f/log.md', workflow_output_cap: 1e9, codex: false }, ...s2.args)
  check(r2.cycles === 3 && s2.calls.filter(c => c.label.startsWith('fix')).map(c => c.model || '-').join() === '-,opus,opus' && s2.calls[0].label === 'review:claude',
    'verify-change: toggle off goes straight to Claude; the loop stops at 3 cycles; cycles 2 and 3 run opus')
  const A = { workitem_id: 'f', base: 'b', shape: 's', plan: 'p', checklist: 'Stage: production\nc', stage: 'production', qa_battery: ['pytest'], log: 'docs/f/log.md', workflow_output_cap: 1e9 }
  const QA_PASS = issues => ({ commit: 'h', ran: [{ command: 'pytest', result: 'pass' }], gaps: [], issues, flakes: [] })
  // Use the installed renderer. All three review calls must follow the same sources and pin.
  writeFileSync(join(OUT, 'README.md'), '---\nstage: production\n---\n')
  const checklist = execFileSync('python3', [join(ROOT, 'plugins/pd/scripts/pd-review-prompt'), '--references', 'verifying', OUT], { encoding: 'utf8' })
  const head = 'd'.repeat(40)
  const snapshot = join(OUT, 'review.diff')
  async function pointerReview(text, commit = head) {
    const reviewer = stubs(l => l.startsWith('review:codex') ? null : l === 'review:claude'
      ? { approved: true, stage: 'production', issues: [], summary: '' }
      : { ...QA_PASS([]), commit })
    await run({ ...A, checklist, review_head: head, review_snapshot: snapshot, assumptions: [text] }, ...reviewer.args)
    return reviewer.calls.filter(c => c.label.startsWith('review:'))
  }
  const short = await pointerReview('saved assumption')
  const long = await pointerReview('saved assumption'.repeat(5000))
  check(short.map(c => c.label).join() === 'review:codex,review:codex:retry,review:claude'
    && short.every((c, i) => c.prompt.includes(checklist) && c.prompt.includes('b..' + head)
      && c.prompt.includes('docs/f/log.md') && c.prompt.includes(snapshot) && !c.prompt.includes('saved assumption')
      && c.prompt === long[i].prompt && keys(c.schema.properties) === keys(verify.review)),
  'verify-change: compact review pointers survive retry and fallback without copying saved assumptions')
  const noPin = await run({ ...A, checklist }, ...stubs(answer).args).then(() => '', e => e.message)
  const moved = await pointerReview('saved assumption', 'e'.repeat(40)).then(() => '', e => e.message)
  check(noPin.includes('review_head') && moved.includes('review_head'), 'verify-change: refuse absent and stale review revisions')
  const abbreviated = await pointerReview('saved assumption', head.slice(0, 8)).then(() => '', e => e.message)
  check(abbreviated.includes('review_head'), 'verify-change: refuse an abbreviated first QA commit')
  check(/^(?:[a-f0-9]{40}|[a-f0-9]{64})$/.test(verify.qa.commit), 'verify-change: the QA example uses a full commit ID')
  const qaCalls = s.calls.filter(c => c.label.startsWith('qa:'))
  check(qaCalls.length === 2 && qaCalls.every(c => c.prompt.includes('full output of git rev-parse HEAD')),
    'verify-change: first QA and reruns request the full tested commit ID')
  // The fallback agent can read the prepared proof. It has no shell or Git tool.
  const item = mkdtempSync(join(OUT, 'checkout-'))
  const git = (...args) => execFileSync('git', ['-C', item, ...args], { encoding: 'utf8' }).trim()
  function commitFixture() {
    git('add', '-A')
    git('-c', 'user.name=Fixture', '-c', 'user.email=test@example.invalid', '-c', 'commit.gpgsign=false', 'commit', '-qm', 'fixture')
    return git('rev-parse', 'HEAD')
  }
  git('init', '-q')
  writeFileSync(join(item, 'README.md'), '---\nstage: production\n---\n')
  const base = commitFixture()
  writeFileSync(join(item, 'log.md'), '## 2026-01-10 09:00+08:00 capped verify\nAssumptions:\n- A1: pending\n')
  const reviewHead = commitFixture()
  writeFileSync(snapshot, execFileSync('python3', [join(ROOT, 'plugins/pd/scripts/pd-review-prompt'), '--snapshot', base, 'verifying', item]))
  for (const problem of ['no QA', 'unreadable', 'missing snapshot', 'restricted']) {
    const reader = stubs((label, prompt) => {
      if (label === 'qa:1') return problem === 'no QA' ? null : { ...QA_PASS([]), commit: reviewHead }
      if (label !== 'review:claude') return null
      const source = readFileSync(snapshot, 'utf8')
      const usable = prompt.includes(snapshot) && prompt.includes('Read') && source.includes(checklist)
        && prompt.includes('Raw logs') && source.includes(reviewHead) && source.includes('Checkout: ')
        && source.includes(base) && source.includes('diff --git') && source.includes('#A1')
        && readFileSync(join(item, 'log.md'), 'utf8').includes('A1:')
      const issue = problem === 'unreadable' ? { ...ISS, id: 'R0', category: 'handoff' } : ISS
      return { approved: usable && problem === 'restricted', stage: 'production',
        issues: usable && problem === 'restricted' ? [] : [issue], summary: '' }
    })
    const result = await run({ ...A, base, checklist, codex: false, review_head: reviewHead, log: join(item, 'log.md'),
      review_snapshot: problem === 'missing snapshot' ? null : snapshot }, ...reader.args).catch(e => e)
    check((problem === 'restricted' ? result.review?.approved : result instanceof Error)
      && !reader.calls.some(c => c.label.startsWith('fix:')), `verify-change: ${problem} on a read-only reviewer`)
  }
  const s3 = stubs(l => l.startsWith('review') ? { approved: true, stage: 'production', issues: [], summary: '' } : l.startsWith('qa') ? QA_PASS([{ ...ISS, id: 'Q1' }])
    : { fixes: [{ issue: 'Q1', commit: 'f1', test: 't::a' }], rejections: [] })
  const r3 = await run({ ...A, codex: false }, ...s3.args)
  check(r3.cycles === 3 && r3.qa.issues.some(i => i.id === 'Q1' && i.severity === 'blocker'),
    `verify-change: a claimed fix doesn't settle a QA blocker the next QA run still reports (cycles ${r3.cycles})`)
  const REM = { ...ISS, file: 'src/legacy.js', line: 42, claim: 'alias with no external consumer' }
  const s5 = stubs(l => l.startsWith('review') ? { approved: false, stage: 'production', issues: [REM], summary: '' } : l.startsWith('fix') ? { fixes: [{ issue: 'R1', commit: 'd1', test: '' }], rejections: [] } : QA_PASS([]))
  const r5 = await run({ ...A, codex: false }, ...s5.args), qa2 = (s5.calls.find(c => c.label === 'qa:2') || { prompt: '' }).prompt
  check(r5.cycles === 1 && s5.calls.find(c => c.label === 'fix:1').prompt.includes('no new test, and its test is empty')
    && qa2.includes('"file":"src/legacy.js","line":42') && qa2.includes('for a removal (empty test), its commit deletes the code at its finding'),
    'verify-change: a removal fix (empty test) reaches QA with its finding\'s file:line, for QA to check the deletion')
  const APPROVED = { approved: true, stage: 'production', issues: [], summary: '' }, ran = (...rs) => ({ commit: 'h', ran: rs, gaps: [], issues: [], flakes: [] })
  const s6 = stubs(l => l.startsWith('review') ? APPROVED : l.startsWith('fix') ? { fixes: [], rejections: [] }
    : ran({ command: 'pytest', result: 'pass' }, { command: 'pd-lint --isolation b..HEAD', result: 'fail' }))
  const r6 = await run({ ...A, codex: false }, ...s6.args)
  check(r6.cycles === 0 && r6.qa.ran.map(r => r.command).join() === 'pytest' && r6.qa.issues.map(i => `${i.id}:${i.severity}`).join() === 'QX1:warning',
    `verify-change: a failing check outside the battery is a warning, starts no cycle, and leaves ran to the battery (cycles ${r6.cycles})`)
  let q7 = 0
  const s7 = stubs(l => l.startsWith('review') ? APPROVED : l.startsWith('fix') ? { fixes: [], rejections: [] }
    : ran({ command: 'pytest', result: q7++ ? 'pass' : 'fail' }, { command: 'pytest', result: 'pass' }))
  const r7 = await run({ ...A, codex: false }, ...s7.args)
  check(r7.cycles === 1 && s7.calls.find(c => c.label === 'fix:1').prompt.includes('"id":"QB1"'),
    `verify-change: a failing battery command is blocker QB1 even beside a passing line for it, and one cycle fixes it (cycles ${r7.cycles})`)
  let q10 = 0
  const s10 = stubs(l => l.startsWith('review') ? APPROVED : l.startsWith('fix') ? { fixes: [], rejections: [] }
    : q10++ ? { ...ran({ command: 'pytest', result: 'pass' }, { command: 'lint', result: 'fail' }), issues: [{ id: 'QX1', severity: 'warning', category: 'qa-check', file: 's', line: 1, claim: 'pd-lint failed', evidence: '' }] }
    : ran({ command: 'pytest', result: 'fail' }, { command: 'pd-lint', result: 'fail' }))
  const r10 = await run({ ...A, codex: false }, ...s10.args)
  check(r10.cycles === 1 && r10.qa.issues.map(i => `${i.id}:${i.claim}`).join() === 'QX1:pd-lint failed,QX2:lint failed',
    `verify-change: an echoed QX warning survives the next run, and a new one numbers after it (${r10.qa.issues.map(i => i.id)})`)
  let q12 = 0
  const s12 = stubs(l => l.startsWith('review') ? APPROVED : l.startsWith('fix') ? { fixes: [], rejections: [] }
    : q12++ ? { ...ran({ command: 'pytest', result: 'pass' }, { command: 'lint', result: 'pass' }), issues: [{ id: 'QX1', severity: 'warning', category: 'qa-check', file: 's', line: 1, claim: 'lint failed', evidence: '' }] }
    : ran({ command: 'pytest', result: 'fail' }, { command: 'lint', result: 'fail' }))
  const r12 = await run({ ...A, codex: false }, ...s12.args)
  check(s12.calls.find(c => c.label === 'qa:2').prompt.includes('Re-check each of its issues before keeping it (for a QX, re-run its command)'), 'verify-change: QA run 2 re-checks the last run\'s issues instead of echoing them')
  check(r12.cycles === 1 && r12.qa.issues.length === 0, `verify-change: an echoed QX whose command now passes is dropped (${r12.qa.issues.map(i => i.id)})`)
  const s8 = stubs(l => l.startsWith('review') ? APPROVED : l.startsWith('fix') ? { fixes: [], rejections: [{ issue: 'QB1', evidence: 'needs a contract change: shape.md:9' }] }
    : ran({ command: 'pytest', result: 'fail' }))
  const r8 = await run({ ...A, codex: false }, ...s8.args)
  check(r7.qa.issues.length === 0 && s7.calls.find(c => c.label === 'fix:1').prompt.includes('"file":"s","line":1'), 'verify-change: QB1 carries a file:line the log parser reads, and clears once the battery passes')
  check(r8.cycles === 1 && r8.rejections.length === 1, `verify-change: a rejected battery failure ends the loop for the user's ruling (cycles ${r8.cycles})`)
  const s9 = stubs(l => l.startsWith('review') ? APPROVED : l.startsWith('fix') ? { fixes: [], rejections: [] } : l.startsWith('qa') ? null : null)
  const r9 = await run({ ...A, codex: false }, ...s9.args)
  check(r9.cycles === 0, `verify-change: no QA result starts no fix cycle; the exit gate stops on the missing battery (cycles ${r9.cycles})`)
  const s11 = stubs(l => l.startsWith('review') ? APPROVED : l.startsWith('fix') ? { fixes: [], rejections: [] } : ran())
  const r11 = await run({ ...A, codex: false }, ...s11.args)
  check(r11.cycles === 0 && r11.qa.ran.length === 0 && r11.qa.issues.length === 0, `verify-change: a battery line missing from ran raises no issue and no cycle; the gate catches it (cycles ${r11.cycles})`)
  check(s5.calls.find(c => c.label === 'fix:1').prompt.includes('Change code and tests only, never s or p'), 'verify-change: the fixer never edits shape.md or plan.md')
  const s4 = stubs(l => l.startsWith('review') ? null : l.startsWith('fix') ? { fixes: [], rejections: [] } : QA_PASS([]))
  const r4 = await run(A, ...s4.args)
  check(r4.reviewed_by === null && r4.review.issues.map(i => `${i.id}:${i.severity}:${i.file}:${i.line}`).join() === 'R0:blocker:s:1'
    && r4.cycles === 0 && !s4.calls.some(c => c.label.startsWith('fix')),
    `verify-change: no usable review: reviewed_by null, an R0 blocker, no fix cycle spent on it (${r4.reviewed_by}, ${r4.cycles})`)
  // VerifyArgs: stage and its checklist line are checked before any agent call (B13).
  const refused = async extra => {
    const sx = stubs(answer)
    const msg = await run({ ...A, ...extra }, ...sx.args).then(() => 'ran', e => e.message)
    return { msg, calls: sx.calls.length }
  }
  for (const [what, extra, arg] of [['no stage', { stage: undefined }, 'args.stage'], ['stage beta', { stage: 'beta' }, 'args.stage'],
    ['a checklist for another stage', { stage: 'mvp' }, 'args.checklist']]) {
    const x = await refused(extra)
    check(x.msg.includes(arg) && x.calls === 0, `verify-change: ${what} throws naming ${arg}, with no agent call (${x.msg}, ${x.calls} calls)`)
  }
  // The stage reaches the result and its review, including the no-usable-review fallback (B14, B45).
  const MVP = { ...A, stage: 'mvp', checklist: 'Stage: mvp\nc', codex: false }
  const sm = stubs(l => l.startsWith('review') ? { ...APPROVED, stage: 'mvp' } : l.startsWith('fix') ? { fixes: [], rejections: [] } : QA_PASS([]))
  const rm = await run(MVP, ...sm.args)
  check(rm.stage === 'mvp' && rm.review.stage === 'mvp', `verify-change: stage mvp reaches the result and its review (${rm.stage}, ${rm.review.stage})`)
  const sn = stubs(l => l.startsWith('review') ? null : l.startsWith('fix') ? { fixes: [], rejections: [] } : QA_PASS([]))
  const rn = await run(MVP, ...sn.args)
  check(rn.stage === 'mvp' && rn.review.stage === 'mvp' && rn.review.issues[0].id === 'R0', `verify-change: the fallback review carries stage mvp (${rn.review.stage})`)
  // ReviewSchema: REVIEW equals the json block under "The review call", compared structurally (B41).
  const canon = v => Array.isArray(v) ? v.map(canon) : v && typeof v === 'object'
    ? Object.fromEntries(Object.keys(v).sort().map(k => [k, ['required', 'enum'].includes(k) && Array.isArray(v[k]) ? [...v[k]].sort() : canon(v[k])])) : v
  const schemaDiff = (mdSchema, jsSchema) => J(canon(mdSchema)) === J(canon(jsSchema)) ? ''
    : `workflow-results.md "The review call" differs from REVIEW in verify-change.js: ${J(canon(mdSchema))} vs ${J(canon(jsSchema))}`
  const J = JSON.stringify
  const callBlock = JSON.parse(md.match(/^## The review call\n[\s\S]*?```json\n([\s\S]*?)```/m)[1])
  const REVIEW_JS = globalThis.__RESULT.properties.review
  check(schemaDiff(callBlock, REVIEW_JS) === '', `verify-change: REVIEW equals the review call block: ${schemaDiff(callBlock, REVIEW_JS).slice(0, 200)}`)
  const noStage = structuredClone(callBlock)
  delete noStage.properties.stage
  noStage.required = noStage.required.filter(k => k !== 'stage')
  const badEnum = structuredClone(REVIEW_JS)
  badEnum.properties.issues.items.properties.severity.enum = ['blocker', 'warning']
  for (const [what, d] of [['stage missing from the markdown copy', schemaDiff(noStage, REVIEW_JS)], ['a severity enum changed on one side', schemaDiff(callBlock, badEnum)]])
    check(d.includes('workflow-results.md') && d.includes('verify-change.js'), `verify-change: ${what} fails the comparison naming both files`)
  // RESULT and the verify-change block both carry stage (B14).
  check('stage' in verify && 'stage' in verify.review && 'stage' in globalThis.__RESULT.properties && 'stage' in REVIEW_JS.properties,
    'verify-change: stage is in RESULT, its REVIEW and the verify-change block of workflow-results.md')
}
// research-fanout and rca-fanout. An agent is lost when it returns null or when its call throws.
const LOSSES = [['returns nothing', () => null], ['throws', () => { throw new Error('agent died') }]]
const names = r => JSON.stringify(Array.isArray(r.unanswered) ? [...r.unanswered].sort() : r.unanswered)
const fanoutFields = (r, what) => check('unanswered' in fanout && keys(r) === keys({ ...every, ...fanout }) && keys(r) === keys(globalThis.__RESULT.properties),
  `C11 ${what}: result fields equal RESULT and the fan-out block, unanswered included: ${keys(r)}`)
{
  const { meta, run } = await load('research-fanout')
  const s = stubs(l => ({ findings: [{ claim: l, evidence: 'e', source: 's' }] }))
  const r = await run({ question: 'q', source: 'b.md', lenses: [{ name: 'risk', brief: 'b' }], workflow_output_cap: 1e9 }, ...s.args)
  const want = Object.keys(fanout.findings[0]).filter(k => k !== 'verdict').sort().join(',')
  fanoutFields(r, 'research-fanout')
  check(keys(r.findings[0]) === want, `research-fanout: finding fields equal: ${keys(r.findings[0])}`)
  check(s.calls.map(c => c.agentType).join() === 'pd:codebase-explorer,pd:internet-researcher,pd:skill-searcher,pd:advisor,pd:ras-synthesizer' && phasesOk(meta, s.calls), 'research-fanout: the researchers, one advisor per lens, then the synthesizer')
  const A = { question: 'q', source: 'b.md', lenses: [{ name: 'risk', brief: 'b' }], workflow_output_cap: 1e9 }
  for (const [how, lose] of LOSSES) {
    const lost = await run(A, ...stubs(l => l === 'web' || l === 'synthesize' ? lose() : { findings: l === 'skills' ? [] : [{ claim: l, evidence: 'e', source: 's' }] }).args)
    check(names(lost) === '["synthesize","web"]' && lost.findings.map(f => f.claim).join() === 'codebase,advisor:risk' && names(r) === '[]',
      `C8 research-fanout: names an agent that ${how}, not an empty answer: ${names(lost)}, all answering ${names(r)}`)
  }
  const capped = await run({ ...A, lenses: [], workflow_output_cap: 3000 }, ...stubs(l => ({ findings: [{ claim: l, evidence: 'e', source: 's' }] })).args)
  check(capped.stopped === 'budget' && names(capped) === '["synthesize"]', `C9 research-fanout: an agent the cap never started is named: ${capped.stopped}, ${names(capped)}`)
}
{
  const { meta, run } = await load('rca-fanout')
  const s = stubs((l, p) => l.startsWith('investigate') ? { supported: !p.includes('h3'), claim: l, evidence: 'e', source: 's' } : { refuted: l === 'refute:2', evidence: 'no' })
  const r = await run({ symptom: 'x', source: 'r.md', hypotheses: ['h1', 'h2', 'h3'], workflow_output_cap: 1e9 }, ...s.args)
  fanoutFields(r, 'rca-fanout')
  check(keys(r.findings[0]) === keys(fanout.findings[0]), `rca-fanout: finding fields equal: ${keys(r.findings[0])}`)
  const VERDICTS = 'refuted,survived,unchecked'
  const schema = [...globalThis.__RESULT.properties.findings.items.properties.verdict.enum].sort().join()
  const bullet = (md.match(/^- \*\*`verdict`:\*\*.*$/m) || [''])[0]
  const named = [...new Set([...bullet.matchAll(/`([^`]+)`/g)].map(m => m[1]))].filter(w => !['verdict', 'rca-fanout'].includes(w)).sort().join()
  check(schema === VERDICTS && named === VERDICTS, `C11 rca-fanout: RESULT and the verdict bullet name the same three verdicts: ${schema} / ${named}`)
  check(r.findings.map(f => f.verdict).join() === 'survived,refuted,refuted' && s.calls.length === 5 && phasesOk(meta, s.calls), `rca-fanout: verdicts ${r.findings.map(f => f.verdict)}`)
  const A = { symptom: 'x', source: 'r.md', hypotheses: ['h1', 'h2'], workflow_output_cap: 1e9 }
  const cause = l => ({ supported: true, claim: `claim ${l}`, evidence: `evidence ${l}`, source: 's' })
  const rows = x => JSON.stringify(x.findings.map(f => [f.claim, f.verdict, f.evidence]))
  const row = n => [`claim investigate:${n}`, 'unchecked', `evidence investigate:${n}`]
  for (const [how, lose] of LOSSES) {
    const lost = await run(A, ...stubs(l => l === 'investigate:1' ? cause(l) : lose()).args)
    check(rows(lost) === JSON.stringify([row(1)]) && names(lost) === '["investigate:2","refute:1"]',
      `C10 rca-fanout: a refuter that ${how} leaves its cause unchecked, and the lost agents are named: ${rows(lost)} ${names(lost)}`)
  }
  const capped = await run({ ...A, workflow_output_cap: 2000 }, ...stubs(l => cause(l)).args)
  check(capped.stopped === 'budget' && rows(capped) === JSON.stringify([row(1), row(2)]) && names(capped) === '["refute:1","refute:2"]',
    `C10 rca-fanout: a cap after the investigators leaves every cause unchecked: ${rows(capped)} ${names(capped)}`)
  check(names(r) === '[]', `C10 rca-fanout: every needed agent answering names nobody: ${names(r)}`)
}
// The skills' reading steps (B8).
{
  const skill = p => readFileSync(`${ROOT}/plugins/pd/skills/${p}`, 'utf8')
  const cut = (text, re) => (text.match(re) || [''])[0]
  const has = (text, ...res) => res.every(re => re.test(text))
  // A label and its word must share a line, so one label's word can't satisfy another's check.
  const line = (text, label) => text.split('\n').filter(l => l.includes(label)).join('\n')
  const NEVER = /never as refuted or as nothing found/i
  const step5 = cut(skill('root-cause-analysis/SKILL.md'), /^## 5\.[\s\S]*?(?=^## 6\.)/m)
  check(has(step5, /hypotheses explored/i, /one report per label/i, NEVER) && has(line(step5, '`investigate:<n>`'), /untested/i)
    && has(line(step5, '`refute:<n>`'), /unchecked/i, /not also (listed as )?untested/i, /not (named )?(as )?a root cause unless/i),
    'C13 root-cause-analysis step 5 says how to report each lost agent')
  const verdicts = cut(skill('root-cause-analysis/references/rca-report-template.md'), /^### Hypotheses Explored[\s\S]*?(?=^### )/m)
  check(has(verdicts, /\bUntested\b/, /\bUnchecked\b/), 'C13 rca report template offers Untested and Unchecked verdicts')
  const around = cut(skill('brainstorming/SKILL.md'), /^- \*\*Around the run:\*\*.*(\n  .*)*/m)
  check(has(around, /Research Summary/, /one report per label/i, NEVER, /source or (a )?lens/i, /not covered/i, /`synthesize`[^\n]*not merged/i),
    'C13 brainstorming "Around the run" says how to report each lost agent')
}
console.log(fails ? `${fails} failed` : 'all passed')
process.exit(fails ? 1 : 0)
