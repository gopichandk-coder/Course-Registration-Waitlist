# Course Registration Design

## Boundary

This service manages enrollment, dropping, and waitlisting for one in-memory course offering. It is intentionally not a course catalog or identity system.

## Data and API

- `Learner`: `learner_id` plus a set of completed course IDs. Legacy `prerequisitePassed` Boolean values remain accepted for compatibility.
- `CourseOffering`: offering ID, capacity, enrolled learner IDs, and an ordered waitlist of learner IDs.
- `RegistrationResult`: success flag, machine-readable status, and human-readable message.
- `snapshot()`: a fresh mapping of offering details, tuple-valued membership lists, seat counts, and eligibility counts.

### Public operations

| Operation | Return | Contract |
|---|---|---|
| `CourseOffering(offering_id: str, capacity: int, prerequisite_course: str = "C-101")` | `CourseOffering` | Creates one offering. Empty IDs or negative capacity raise `ValueError`; non-integer capacity (including `bool`) raises `TypeError`. |
| `register_learner(learner: Learner) -> None` | None | Adds or replaces the learner's current prerequisite data. An empty learner ID raises `ValueError`. |
| `enroll(learner: Learner) -> RegistrationResult` | `RegistrationResult` | Adds an eligible learner to an open seat. An ineligible learner is added to the ineligible waitlist, even when seats are open; when full, any learner may join the waitlist. Waitlisting does not consume a seat. Repeated requests do not create duplicate entries. |
| `drop(learner_id: str) -> RegistrationResult` | `RegistrationResult` | Removes an enrolled learner and promotes the earliest eligible waitlisted learner, if any. A waitlisted or unknown learner is not dropped. |
| `snapshot() -> dict[str, object]` | `dict[str, object]` | Returns a new mapping with offering ID, capacity, prerequisite, enrolled/waitlist tuples, open seats, and eligibility counts/lists. |

### `RegistrationResult` statuses

Every result has `success: bool`, `status: str`, and `message: str`.

| Operation | Status | Success | Meaning |
|---|---|---:|---|
| `enroll` | `invalid_request` | No | Learner ID is empty. |
| `enroll` | `already_enrolled` | No | Learner is already enrolled. |
| `enroll` | `already_waitlisted` | No | Learner already has a waitlist entry. |
| `enroll` | `enrolled` | Yes | Learner was added to an available seat. |
| `enroll` | `waitlisted` | Yes | Learner was added to the waitlist. The message distinguishes a full offering from an ineligible learner waiting despite open seats. |
| `drop` | `invalid_request` | No | Learner ID is empty. |
| `drop` | `not_enrolled` | No | Learner is unknown or is on the waitlist rather than enrolled. |
| `drop` | `dropped` | Yes | Learner was removed; `message` indicates whether a learner was promoted. |

## Policy

- Direct enrollment requires the learner to have completed the `C-101` prerequisite course.
- When a course has available capacity, an eligible learner is enrolled and a prerequisite-ineligible learner is recorded on the waitlist; only eligible learners occupy seats.
- When the course is full, every learner may join the waitlist once, regardless of prerequisite status.
- A learner cannot be enrolled and waitlisted at the same time.
- Duplicate enrollment requests and repeated drops preserve state and return clear failure results.
- When an enrolled learner drops, the service scans the FIFO waitlist from front to back. It skips ineligible entries in place, promotes the earliest eligible learner, and removes only that learner.
- Remaining waitlist entries retain their relative order. Ineligible entries are never promoted.

## Capacity Invariants

- Capacity is a non-negative integer.
- The enrolled list never exceeds capacity.
- Every successful operation is executed while holding one `threading.RLock`.
- Waitlist membership is unique.

## Concurrency and Persistence

All reads and mutations use an in-process `RLock`, making each public operation atomic. This is a process-local implementation. It has no database and is lost when the process exits. It does not coordinate multiple Python processes or machines.

## Assumptions and Tradeoffs

- The in-memory map represents the latest prerequisite state supplied by the caller.
- Learner IDs are caller-defined non-empty strings.
- The bounded fallback prioritizes correctness and inspectability over production identity, persistence, or HTTP infrastructure.
