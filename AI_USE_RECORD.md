# AI Use Record

## Engineering activities

### Prompt 1: Implement the approved fallback

Prompt summary: Implement the bounded course-registration policy in a single offering, using an in-memory Python store and `threading.RLock`, with focused `unittest` coverage and required documents.

AI response summary: Proposed a `CourseOffering` API, explicit result objects, ordered waitlist scanning, standard-library tests, and concise documents.

Disposition:
- Accepted: bounded one-offering scope, explicit statuses, RLock, and unittest.
- Modified: waitlist re-enrollment was explicitly kept as a duplicate result rather than allowing it to bypass FIFO.
- Verified: independently ran `python -m unittest -v test_course_registration.py`; the initial 7-test revision passed, then the expanded 12-test revision passed after final corrections.

### Prompt 2: Tighten duplicate and promotion behavior

Prompt summary: Review the implementation for state corruption, FIFO skipping, and duplicate/repeated operation behavior.

AI response summary: Identified that existing waitlist entries should not be promoted merely by calling `enroll()` and suggested removing the bypass.

Disposition:
- Accepted: waitlisted entries always return `already_waitlisted` and promotion occurs only on drop.
- Modified: replaced the placeholder repeated-drop assertion with real snapshot checks.
- Verified: reran the focused test module after QA and review findings; the current suite passed 15 tests.

### Prompt 3: Add manual-test commands and policy visibility

Prompt summary: Add clear documentation for the skip and retain promotion policies, counts for eligible and ineligible users and queue waiting users, and commands for manual enrollment/drop testing.

AI response summary: Added an interactive standard-library console, snapshot count fields, policy comparison documentation, and a manual command guide.

Disposition:
- Accepted: retained the existing one-offering in-memory boundary and skip-and-retain active policy.
- Accepted: exposed eligibility totals and queue entries through `snapshot()` and `counts`.
- Modified: manual testing is implemented as an interactive console rather than a database or HTTP service.
- Verified: run the focused snapshot count test and the full unit suite after implementation.

### Prompt 4: Implement the bounded course-registration fallback

Prompt summary: Create a runnable implementation from the assessment requirement, with one course offering, prerequisite checks, FIFO waitlisting, duplicate handling, thread-safe operations, and focused tests.

AI response summary: Proposed `Learner`, `CourseOffering`, and `RegistrationResult` types; an in-memory enrollment and waitlist store protected by `threading.RLock`; an ordered skip-and-retain promotion loop; and `unittest` coverage for capacity and failure cases.

Disposition:
- Accepted: kept the implementation limited to one in-memory offering and used standard-library dependencies.
- Accepted: used explicit machine-readable registration statuses and RLock-protected public operations.
- Modified: retained ineligible waitlist entries in place while scanning forward for the earliest eligible learner.
- Rejected: did not add a frontend, database, identity system, course catalog, or general product framework because they are outside the assessment scope.
- Verified: independently ran `python -m unittest -v test_course_registration.py` and reviewed the resulting 15-test suite.

### Prompt 5: Add a reusable, understandable manual-test interface

Prompt summary: Provide an interactive way to demonstrate enrollment, waitlisting, dropping, promotion, and eligibility counts without an HTTP service or external dependencies.

AI response summary: Added `course_cli.py` with `seed`, `enroll-set`, `enroll`, `drop`, `status`, `counts`, `help`, and `exit` commands. Eligibility is derived from completed course sets; the console shows policy state and queue counts.

Disposition:
- Accepted: created a standard-input/standard-output console for manual demonstrations.
- Accepted: used the existing `Learner` and `CourseOffering` API rather than duplicating registration logic.
- Modified: predefined only the small CLI seed set needed for the assessment scenario; unknown learners are treated as not having C-101.
- Verified: compared console output with the implementation snapshot and reran the focused test module.

### Prompt 6: Document setup, behavior, policies, and manual scenarios

Prompt summary: Make the solution clear to another engineer and to an interviewer, and provide proportionate setup and verification instructions.

AI response summary: Updated `README.md`, `DESIGN.md`, `POLICIES.md`, and `commands.md` with Windows setup commands, API and capacity invariants, the Skip Policy, manual test steps, and limitation/assumption notes.

Disposition:
- Accepted: documented the C-101 prerequisite, in-memory persistence, process-local locking, and bounded one-offering scope.
- Accepted: added setup and discovery commands for running tests.
- Modified: kept the documentation proportional to the feature and removed any implication that this submission was a general AI agent or production registration platform.
- Verified: checked commands and examples against the current CLI and test behavior.

### Prompt 7: Review edge cases and state-preserving behavior

Prompt summary: Check duplicate enrollment, repeated drops, invalid requests, full and zero capacity, waitlist ordering, prerequisite changes, and concurrent operations.

AI response summary: Recommended explicit duplicate and invalid statuses, preservation of waitlist relative order, and direct tests of concurrent duplicate enrollment, repeated drops, and capacity enforcement.

Disposition:
- Accepted: duplicate enrollments return `already_enrolled` or `already_waitlisted`; repeated/invalid drops return clear failure statuses.
- Accepted: the service rejects direct ineligible enrollment when capacity remains and permits eligible and ineligible waitlisting when full.
- Accepted: concurrent operations use RLock-protected state changes and are covered with focused threading tests.
- Modified: waitlist eligibility is recalculated at promotion time from each learner's current stored state.
- Rejected: no bypass was allowed that could promote a waitlisted entry merely by calling `enroll()` again.
- Verified: the test suite exercises available/full/zero capacity, duplicate operations, FIFO skipping, invalid values, snapshot counts, and concurrency.

### Prompt 9: Allow new eligible learners and protect the final seat

Prompt summary: Ensure new learner enrollments are possible without weakening prerequisite validation, and address the race where concurrent requests compete for the last available seat.

AI response summary: Extended the CLI enrollment command to accept completed course IDs for new learner IDs, preserving the existing seeded examples and the C-101 prerequisite. Added regression coverage for new learner enrollment and two distinct learners competing concurrently for a single seat. The service already guards the capacity check and enrollment/waitlist mutation with the same `RLock`.

Disposition:
- Accepted: new IDs can enroll when their supplied completed courses satisfy the prerequisite; unqualified new IDs remain rejected while a seat is available.
- Accepted: simultaneous eligible requests for the last seat are serialized by the existing per-offering `RLock`; the winner enrolls and the other is waitlisted.
- Modified: updated the CLI help and manual-test documentation with `enroll <learner-id> [completed-course ...]`.
- Accepted: corrected the manual scenario expectation to reflect promotion of Erin when Alice drops.
- Verified: ran `python -m unittest -v test_course_registration.py`; all 17 tests passed, including explicit new-learner and last-seat concurrency cases.

### Prompt 8: Produce an accurate interview-ready AI use record

Prompt summary: Replace stale or incomplete AI-use documentation with an accurate summary of prompts, response contributions, decisions, independent review, and evidence.

AI response summary: Consolidated the engineering activities into a transparent record, explicitly separating accepted, modified, and rejected AI suggestions and linking each activity to workspace files and verification.

Disposition:
- Accepted: retained only verified behavior and test evidence.
- Accepted: recorded the implementation, review, CLI, policy, and documentation contributions without overstating AI autonomy.
- Modified: described the AI as an assistant to a human-governed implementation, not as the owner or independent verifier of the work.
- Rejected: did not claim verification that was not performed or reproduce confidential or unrelated session content.
- Verified: current workspace files and the recorded `unittest` command agree with this record.

## Files and decisions informed

- `src/course_registration/service.py`: core data types, capacity and prerequisite rules, waitlist membership, FIFO promotion, snapshot counts, and RLock concurrency.
- `src/course_registration/cli.py`: interactive manual demonstration and eligibility/count output.
- `tests/test_course_registration.py`: focused functional, validation, policy, snapshot, and concurrency coverage.
- `src/course_registration/__init__.py`: public package exports.
- `pyproject.toml`: installable `src`-layout package and CLI entry point.
- `README.md`: setup, test commands, minimal API example, behavior, manual console, and limitations.
- `docs/DESIGN.md`: service boundary, API, capacity invariants, policy, concurrency, persistence, assumptions, and tradeoffs.
- `docs/POLICIES.md`: comparison of Skip and Retain policies and the active Skip Policy.
- `docs/commands.md`: reproducible manual test scenario and count interpretation.
- `docs/course-registration-waitlist-understanding.md`: task requirements, repository understanding, decisions, risks, and acceptance traceability.
- `AI_USE_RECORD.md`: traceability for AI-assisted decisions and verification.

## Independent verification evidence

Commands:

```powershell
python -m pip install -e .
python -m unittest discover -s tests -v
```

Result: 17 tests ran successfully, including automatic CLI eligibility resolution, the C-101 completed-course prerequisite, new learner enrollment, capacity 3 behavior, full and zero capacity, invalid values, duplicate requests, FIFO skipping/promotion, repeated drops, final-seat concurrency, concurrent capacity enforcement, and eligibility-count snapshots.

The implementation was independently reviewed for:
- state preservation after duplicate enrollment and repeated drops,
- no capacity overfill under concurrent operations,
- safe handling of distinct learners competing for the final seat,
- no duplicate waitlist or enrollment membership,
- ineligible entries remaining in place under the Skip Policy,
- eligibility recalculation during promotion,
- clear invalid/duplicate operation results,
- and documented limitations for in-memory, process-local operation.

### Prompt 10: Keep the AI-use record current for every request

Date: 2026-12-02

Prompt summary: Require each new user request to update the AI-use record, and make that expectation persistent in the repository's Copilot instructions.

AI response summary: Updated `.github/copilot-instructions.md` to require a dated, concise record entry for every user request, including the request and response summaries, decision dispositions, affected files/decisions, and applicable verification. Added guidance not to copy sensitive prompt content and to record when no implementation verification applies.

Disposition:
- Accepted: record each new user request as part of completing it, rather than deferring the documentation.
- Modified: summarize request content and omit secrets or unnecessary sensitive details.
- Verified: inspected the updated repository instructions and this appended record entry; documentation-only change, so no tests were applicable.

### Prompt 11: Organize the project and preserve task understanding

Date: 2026-12-02

Prompt summary: Introduce a conventional Python folder structure, document the current implementation in a task-named understanding document, and update agent guidance so future `task.md` work creates or updates the matching document.

AI response summary: Moved the package to `src/course_registration`, tests to `tests`, and design/policy/manual guides to `docs`; added an installable `pyproject.toml`, package exports, `.gitignore`, a task-specific understanding document, and updated README/test/CLI commands. Updated global Copilot instructions and the Orchestrator, Business Analyst, Solution Architect, Software Engineer, QA Engineer, and Code Reviewer agent guidance to use and maintain one matching understanding document per task.

Disposition:
- Accepted: adopted a `src/`, `tests/`, `docs/` layout and a standard editable-install workflow.
- Accepted: kept the original assessment brief at the root as `task.md` and the AI-use record at the root.
- Accepted: named the current understanding document `docs/course-registration-waitlist-understanding.md`.
- Modified: future tasks reuse/update the same document when continuing the same task and create a separate one only for materially different tasks.
- Verified: `python -m pip install -e .` succeeded; `python -m unittest discover -s tests -v` passed all 17 tests. CLI smoke test uses `python -m course_registration.cli`.

No credentials or sensitive information were used in AI prompts or this record.
