# Course Registration Waitlist — Task Understanding

## Source and objective

Source: [`task.md`](../task.md), the Focused AI-Assisted Engineering Assessment: Course Waitlist.

Implement a reliable, bounded enrollment and waitlist workflow for one course offering. The assessment also expects focused tests, proportionate design and setup documentation, and a candid record of AI assistance and independent verification.

## Scope

### Included

- Enroll and drop learners for one offering.
- Enforce the offering capacity and prerequisite rule.
- Add learners to a FIFO waitlist when the offering is full.
- Promote the earliest eligible learner when an enrolled learner drops.
- Return clear results for duplicate and invalid operations.
- Protect concurrent operations against over-enrollment.
- Provide a small CLI for manual demonstration.
- Document behavior, assumptions, tests, and AI use.

### Excluded

No frontend, catalog, payment, identity integration, multi-term system, deployment, database, or configurable policy engine is included. This is intentionally an in-memory service prototype, not a production registration platform.

## Current structure and responsibilities

- `src/course_registration/service.py`: `Learner`, `RegistrationResult`, and `CourseOffering`; owns capacity, eligibility, enrollment, drop, waitlist promotion, snapshots, and synchronization.
- `src/course_registration/cli.py`: interactive manual-test console; can enroll seeded users or new IDs with supplied completed course IDs.
- `src/course_registration/__init__.py`: public package exports.
- `tests/test_course_registration.py`: behavior, validation, FIFO policy, CLI helper, and concurrency tests.
- `docs/DESIGN.md`: service design, invariants, tradeoffs, concurrency, and persistence.
- `docs/POLICIES.md`: skip-and-retain policy and the unimplemented retain alternative.
- `docs/commands.md`: reproducible manual CLI scenarios.
- `AI_USE_RECORD.md`: dated prompts/work summaries, decision dispositions, and verification evidence.
- `.github/agents/`: role-specific AI engineering guidance.
- `pyproject.toml`: installable `src`-layout Python package and CLI entry point.

## Confirmed rules and current decisions

1. The offering prerequisite defaults to `C-101`.
2. With an open seat, eligible learners enroll. Ineligible learners are recorded on the waitlist and do not consume seats.
3. Eligible or ineligible learners may join the waitlist once; duplicate enrollment/waitlist requests do not create duplicate entries.
4. On drop, the service scans in waitlist order, skips ineligible learners without removing or reordering them, and promotes the first eligible learner.
5. Ineligible waitlisted learners remain in the queue and are never promoted unless their current learner record becomes eligible.
6. Each public operation uses the same offering-level `threading.RLock`; the capacity check and state mutation are performed within the lock.
7. New learner IDs are allowed when their supplied completed-course set satisfies the prerequisite. The CLI accepts these courses as optional arguments to `enroll`.
8. State is process-local and non-persistent; the lock does not coordinate separate processes.

## Acceptance criteria traceability

| Assessment need | Implementation/evidence |
|---|---|
| Eligible enrollment while capacity remains | `CourseOffering.enroll`; available-capacity tests |
| Full course waitlisting and duplicate prevention | `CourseOffering.enroll`; duplicate/full tests |
| FIFO promotion after drop | `CourseOffering.drop` and `_promote_waitlisted`; FIFO tests |
| Consistent handling of ineligible waitlist entries | Skip-and-retain behavior; policy and promotion tests |
| Clear invalid/repeated-operation results without state corruption | `RegistrationResult` statuses; validation and repeated-drop tests |
| Concurrent requests cannot exceed capacity | Offering `RLock`; concurrent capacity and last-seat tests |
| Runnable instructions and test evidence | Root `README.md`; `docs/commands.md`; `AI_USE_RECORD.md` |

## Verification commands

From the project root after editable installation:

```powershell
python -m pip install -e .
python -m unittest discover -s tests -v
python -m course_registration.cli --offering C-201 --capacity 3
```

## Risks and open boundaries

- Data disappears when the process exits.
- `RLock` protects threads in one process only; a multi-process service would need transactional persistence or another cross-process coordination mechanism.
- The project intentionally has no user directory, authentication, HTTP API, or authoritative prerequisite source.
- Unknown user IDs in the CLI are ineligible unless completed course IDs are supplied.
- Existing assessment constraints prohibit expanding this into a full product without new approval.

## Maintenance for later tasks

When a new root-level `task.md` is provided, the orchestrator and Business Analyst must inspect it and the current repository, then create or update exactly one task-specific understanding document under `docs/` named `<task-name>-understanding.md`. Reuse the existing document when continuing the same task; create a separate one for a materially different task. Keep the document grounded in current files and decisions, and update the traceability, scope, risks, and verification sections as implementation evolves.
