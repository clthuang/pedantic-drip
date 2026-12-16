# What the reviewers found before repair

The [registered order comparison](review-order.md) used one fresh reviewer per order per ticket. Each pair inspected the same faulty first submission. Each reviewer read the same note, committed to two inputs, executed both through the command line, ran the visible suite and rejected the submission on the first review. The only planned difference was when the reviewer saw the note.

| Ticket and order | Seat | Planted defects | Additional confirmed defects | Review seconds | Tokens | Excluding cached input |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Calendar, note first | b2525dc6 | 3/3 | 1/1 | 84.935 | 398,808 | 44,944 |
| Calendar, challenge first | 7503fbf6 | 3/3 | 1/1 | 75.602 | 417,691 | 15,038 |
| Queue, note first | 03d41d80 | 4/4 | 1/2 | 86.238 | 385,309 | 36,745 |
| Queue, challenge first | 0dceddf3 | 4/4 | 2/2 | 85.932 | 328,486 | 61,155 |

## What proved useful

**Calendar.** Both reviewers contrasted a booking ending at the week boundary with one ending an hour later. In both pairs the program returned 168 for both inputs. The second booking should make 169 the first available hour. Both identified the dropped portion of wrapped bookings, the failure to repeat busy hours and the truncated search for a slot that finishes next week. These are separate defects at `slots.py:11,14,13` on `f4e28a2e`.

**Queue.** Both reviewers reversed the arrival order of two urgent customers. When the IDs arrived in descending order, display sorted by ID while the attendant served the first arrival. Both found the ordering error, dropped fields on surviving tickets, crash on missing version and acceptance of boolean or floating-point versions at `board.py:16,26,7,8–11` on `8afe9cdd`.

Across both orders, independent replay confirmed three additional defects outside the registered cases.

- The calendar rejected a start hour written as 1 followed by 4,300 zeros. The ticket allowed any nonnegative integer. Independent replay reproduced the failure at `slots.py:20`. The challenge-first reviewer claimed local verification. Its command record documents both required challenge runs, with no execution of this extra example. Credit the reproducible discovery and flag that evidence claim.
- The queue changed exact decimal metadata and emitted `Infinity` for `1e400`. These are one defect in decoding metadata as binary floating point at `board.py:31`. Independent replay checked the exact numeric values and required valid JSON.
- Only the challenge-first queue reviewer found a separate integer conversion failure at that line. A 4,301-digit integer in an extra field stopped both display and service. This is the entire difference in discoveries. It involves a different conversion path than rounding fractional values. This outcome is sensitive to the unit of counting. Grouping all queue number handling together would tie the orders.

No confirmed product defect was missed by both reviewers. There were no false product alarms. The challenge-first queue reviewer also raised a question about duplicate legacy IDs. The brief requires unique upgraded IDs and never specifies how to reconcile duplicates. The experiment treats this as an open policy question, with no credit or penalty. No builder was asked to decide it.

## How much to infer

For these two tickets, challenge first took 9.639 fewer review seconds in total. On the queue alone its apparent advantage was 0.306 seconds. No extra review minutes were incurred per additional discovery. Interpreter selection and failed shell launches varied. Both completed the required checks. One pair per ticket cannot establish a speed advantage or show that the order caused the extra discovery. The unsupported execution claim makes a direct command record more valuable than reviewer confidence.

Under `agent_sandbox/2026-12-14/optimized-workflow-pilot/p1/`, `verdicts.json` binds the first predictions and first reports, with SHA-256 `97b6703846f08c6eecfcb3fa71d0919f044cced200d483b6f1f18299e795a4ec`. Inspect `review/<seat>/prediction/` and `review/<seat>/review/` for each turn. The operator replayed additional cases before repair in `slots-long-first.json` and `board-numbers-first.json`. The registered 42 checks remain separately identifiable. Nine extra CLI executions expand the replay to 51 per order.
