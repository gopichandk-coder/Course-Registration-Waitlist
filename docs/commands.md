# Manual Test Commands

Run the interactive console from the workspace:

```powershell
cd C:\Users\admin\Desktop\AI-task
python -m course_registration.cli --offering C-201 --capacity 3
```

## Scenario: Three-seat C-201 enrollment

At the `course>` prompt, enter each command in order.

```text
# 1. View the predefined eligibility sets.
seed
enroll-set

# 2. Enroll three eligible users who completed C-101.
enroll alice
enroll bob
enroll carol

# 3. Queue one ineligible user while the course is full.
enroll dave

# 4. Queue an eligible fourth user.
enroll erin

# 5. Inspect enrolled users and queue order.
status

# 6. Inspect eligibility totals.
counts

# 7. Drop one enrolled eligible user.
drop alice

# 8. Inspect the promotion and remaining queue.
status
counts
```

The eligible set is: `alice`, `bob`, `carol`, and `erin`. They all completed `C-101`.

The ineligible set is: `dave`. Dave has only completed `C-102` and did not complete `C-101`.

Expected result after the drop:

- `alice` is removed from the enrolled list.
- `erin` is promoted into the newly opened seat.
- `dave` remains ineligible and waits in place.
- The active Skip Policy skips ineligible queue entries and promotes the earliest eligible learner.

## Enroll a new learner

The console accepts completed course IDs for learner IDs that are not in the demo seed:

```text
enroll new-learner C-101
```

This enrolls `new-learner` when a seat is available, or adds them to the waitlist when the course is full. Without `C-101`, a new learner is ineligible for direct enrollment:

```text
enroll another-learner
```

## Count Interpretation

- `Eligible enrolled`: prerequisite-eligible learners currently enrolled.
- `Ineligible enrolled`: normally zero, because direct ineligible enrollment is rejected.
- `Eligible waitlist`: eligible users waiting for a seat.
- `Ineligible waitlist`: ineligible users waiting in place.
- `Total eligible`: eligible enrolled plus eligible waitlisted.
- `Total ineligible`: ineligible enrolled plus ineligible waitlisted.
- `Waiting users`: all users in the queue, regardless of eligibility.

## Other Manual Checks

```text
# Try enrolling the same eligible learner twice.
enroll erin

# Try dropping an already removed learner.
drop alice

# Try an unknown learner ID; it has no completed C-101 course.
enroll unknown-user

# Exit the console.
exit
```

A duplicate enrollment should leave the queue/state unchanged and return `already_enrolled` or `already_waitlisted`. Repeated drops should return `not_enrolled` and preserve state.

## Policy Demonstration

The active policy is **Skip**. If the queue is `[dave, erin]` and Dave is ineligible while Erin completed C-101, an enrolled learner drops:

- The ineligible learner is skipped and retained.
- `erin` is promoted.
- The retained ineligible learner remains at the front or in its original relative position.

The alternate **Retain** policy would block promotion when the front learner is ineligible. It is described but not implemented in [POLICIES.md](POLICIES.md).
