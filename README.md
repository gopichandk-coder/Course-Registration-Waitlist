# Course Registration Waitlist

A standard-library Python service for enrollment, dropping, and FIFO waitlist promotion for one course offering.

## Project layout

```text
.
├── .github/
│   ├── agents/
│   └── copilot-instructions.md
├── docs/
│   ├── course-registration-waitlist-understanding.md
│   ├── DESIGN.md
│   ├── POLICIES.md
│   └── commands.md
├── src/
│   └── course_registration/
│       ├── __init__.py
│       ├── cli.py
│       └── service.py
├── tests/
│   └── test_course_registration.py
├── AI_USE_RECORD.md
├── pyproject.toml
└── task.md
```

`src/course_registration` contains the installable application package, `tests` contains automated tests, `docs` contains design and task understanding material, and `.github/agents` contains the role instructions. The original assessment brief remains at the root as `task.md`.

## Setup

Python 3.10 or later is required. There are no runtime third-party dependencies.

```powershell
cd C:\Users\admin\Desktop\AI-task
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
```

## Run tests

```powershell
python -m unittest discover -s tests -v
```

## Run the manual console

```powershell
python -m course_registration.cli --offering C-201 --capacity 3
```

Use `enroll <learner-id> [completed-course ...]`, `drop <learner-id>`, `status`, `counts`, `help`, and `exit`. Predefined demo learners have fixed completed-course sets; provide course IDs to enroll a new learner, for example `enroll new-learner C-101`. A learner without the prerequisite is added to the ineligible waitlist even when seats are available; waitlisting does not consume capacity. See [the manual test guide](docs/commands.md).

## Minimal API usage

```python
from course_registration import CourseOffering, Learner

offering = CourseOffering("C-101", 1)
print(offering.enroll(Learner("learner-1", True)))
print(offering.enroll(Learner("learner-2", False)))
print(offering.drop("learner-1"))
print(offering.snapshot())
```

## Behavior and limitations

An eligible learner can enroll while a seat is open. Ineligible learners are recorded on the waitlist without consuming a seat, whether the offering is full or not. Dropping an enrolled learner promotes the earliest eligible waitlisted learner; ineligible entries are skipped and retained in their relative queue positions.

The service uses an in-process `RLock` for atomic operations. Data is in-memory and lost on process exit; locking does not coordinate multiple processes or machines. There is no HTTP interface, database, authentication, payment, or course catalog.

See [the design](docs/DESIGN.md), [policy comparison](docs/POLICIES.md), and [task understanding](docs/course-registration-waitlist-understanding.md).
