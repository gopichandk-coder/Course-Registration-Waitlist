"""Interactive manual-test console for the in-memory course offering."""

import argparse
import shlex

from . import CourseOffering, Learner


ELIGIBLE_LEARNERS = {
    "alice": ("C-101",),
    "bob": ("C-101", "C-102"),
    "carol": ("C-101",),
    "erin": ("C-101",),
}

INELIGIBLE_LEARNERS = {
    "dave": ("C-102",),
}


def learner_for(learner_id: str, completed_courses: tuple[str, ...] = ()) -> Learner:
    if completed_courses:
        return Learner(learner_id, frozenset(completed_courses))
    if learner_id in ELIGIBLE_LEARNERS:
        return Learner(learner_id, frozenset(ELIGIBLE_LEARNERS[learner_id]))
    if learner_id in INELIGIBLE_LEARNERS:
        return Learner(learner_id, frozenset(INELIGIBLE_LEARNERS[learner_id]))
    return Learner(learner_id, frozenset())


def print_status(offering: CourseOffering) -> None:
    snapshot = offering.snapshot()
    print(f"Offering: {snapshot['offering_id']}")
    print(f"Prerequisite: completed {snapshot['prerequisite_course']}")
    print(f"Capacity: {snapshot['capacity']}")
    print(f"Enrolled: {snapshot['enrolled']}")
    print(f"Waitlist: {snapshot['waitlist']}")
    print(f"Open seats: {snapshot['open_seats']}")


def print_counts(offering: CourseOffering) -> None:
    snapshot = offering.snapshot()
    print(f"Eligible enrolled: {snapshot['eligible_enrolled_count']}")
    print(f"Ineligible enrolled: {snapshot['ineligible_enrolled_count']}")
    print(f"Eligible waitlist: {snapshot['eligible_waitlist_count']} {snapshot['eligible_waitlist']}")
    print(f"Ineligible waitlist: {snapshot['ineligible_waitlist_count']} {snapshot['ineligible_waitlist']}")
    print(f"Total eligible: {snapshot['eligible_count']}")
    print(f"Total ineligible: {snapshot['ineligible_count']}")
    print(f"Waiting users: {len(snapshot['waitlist'])}")


def print_help() -> None:
    print("Commands:")
    print("  seed")
    print("  enroll <learner-id> [completed-course ...]")
    print("  enroll-set")
    print("  New learners can provide completed courses when enrolling")
    print("  drop <learner-id>")
    print("  status")
    print("  counts")
    print("  help")
    print("  exit")


def run_console(offering: CourseOffering) -> None:
    print_help()
    while True:
        try:
            line = input("course> ").strip()
        except EOFError:
            print()
            return

        if not line:
            continue

        try:
            parts = shlex.split(line)
        except ValueError as error:
            print(f"Invalid command: {error}")
            continue

        command = parts[0].lower()
        if command in ("exit", "quit"):
            return
        if command == "help":
            print_help()
        elif command == "status":
            print_status(offering)
        elif command == "counts":
            print_counts(offering)
        elif command == "seed":
            print("Eligible users:")
            for learner_id in ELIGIBLE_LEARNERS:
                print(f"  {learner_id}: completed {ELIGIBLE_LEARNERS[learner_id]}")
            print("Ineligible users:")
            for learner_id in INELIGIBLE_LEARNERS:
                print(f"  {learner_id}: completed {INELIGIBLE_LEARNERS[learner_id]}")
        elif command == "enroll-set":
            print("Eligible set:", ", ".join(ELIGIBLE_LEARNERS))
            print("Ineligible set:", ", ".join(INELIGIBLE_LEARNERS))
        elif command == "enroll" and len(parts) >= 2:
            learner = learner_for(parts[1], tuple(parts[2:]))
            result = offering.enroll(learner)
            print(f"{result.status}: {result.message}")
        elif command == "drop" and len(parts) == 2:
            result = offering.drop(parts[1])
            print(f"{result.status}: {result.message}")
        else:
            print("Unknown or incomplete command. Type 'help'.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Manual-test console for one course offering")
    parser.add_argument("--offering", default="C-201")
    parser.add_argument("--capacity", type=int, default=3)
    args = parser.parse_args()

    try:
        offering = CourseOffering(args.offering, args.capacity)
    except (TypeError, ValueError) as error:
        parser.error(str(error))

    print(f"Started {args.offering} with capacity {args.capacity}.")
    run_console(offering)


if __name__ == "__main__":
    main()
