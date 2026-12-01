# Manual Test Commands

## Setup and automated tests

Run these commands from the project root:

```powershell
cd C:\Users\admin\Desktop\AI-task
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
python -m unittest discover -s tests -v
```

## Start the manual console

After installing the package, run the CLI as a module from the project root:

```powershell
python -m course_registration.cli --offering C-201 --capacity 3
```

## Scenario: Three-seat C-201 enrollment

At the `course>` prompt, enter these commands in order:

```text
seed
enroll-set
enroll alice
enroll bob
enroll carol
enroll dave
enroll erin
status
counts
drop alice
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

With a seat available, this enrolls `new-learner`. Without `C-101`, the learner is added to the ineligible waitlist, even when seats are available, and does not consume a seat:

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

## Other manual checks

After the scenario above:

```text
enroll erin
drop alice
enroll unknown-user
exit
```

A duplicate enrollment should leave the queue/state unchanged and return `already_enrolled` or `already_waitlisted`. Repeated drops should return `not_enrolled` and preserve state.

## Policy Demonstration

The active policy is **Skip**. If the queue is `[dave, erin]` and Dave is ineligible while Erin completed C-101, an enrolled learner drops:

- The ineligible learner is skipped and retained.
- `erin` is promoted.
- The retained ineligible learner remains at the front or in its original relative position.

The alternate **Retain** policy would block promotion when the front learner is ineligible. It is described but not implemented in [POLICIES.md](POLICIES.md).
