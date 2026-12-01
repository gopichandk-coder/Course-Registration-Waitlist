import threading
import unittest

from course_registration import CourseOffering, Learner
from course_registration.cli import learner_for


class CourseOfferingTests(unittest.TestCase):
    def test_cli_resolves_eligibility_from_completed_courses(self):
        alice = learner_for("alice")
        dave = learner_for("dave")
        erin = learner_for("erin")
        unknown = learner_for("unknown-user")

        self.assertTrue(alice.has_completed("C-101"))
        self.assertTrue(erin.has_completed("C-101"))
        self.assertFalse(dave.has_completed("C-101"))
        self.assertFalse(unknown.has_completed("C-101"))

    def test_completed_c101_set_controls_prerequisite(self):
        offering = CourseOffering("C-201", 3, prerequisite_course="C-101")

        eligible = Learner("alice", frozenset(("C-101", "C-102")))
        ineligible = Learner("dave", frozenset(("C-102",)))

        self.assertEqual("enrolled", offering.enroll(eligible).status)
        result = offering.enroll(ineligible)
        snapshot = offering.snapshot()

        self.assertEqual("waitlisted", result.status)
        self.assertEqual(("alice",), snapshot["enrolled"])
        self.assertEqual(("dave",), snapshot["ineligible_waitlist"])
        self.assertEqual(2, snapshot["open_seats"])

    def test_new_learner_can_enroll_when_prerequisite_is_met(self):
        offering = CourseOffering("C-201", 1, prerequisite_course="C-101")

        result = offering.enroll(Learner("new-learner", frozenset(("C-101",))))

        self.assertTrue(result.success)
        self.assertEqual("enrolled", result.status)
        self.assertEqual(("new-learner",), offering.snapshot()["enrolled"])

    def test_available_capacity_enrolls_eligible_and_waitlists_ineligible(self):
        offering = CourseOffering("C-101", 2)

        eligible = offering.enroll(Learner("learner-1", True))
        ineligible = offering.enroll(Learner("learner-2", False))

        self.assertTrue(eligible.success)
        self.assertEqual("enrolled", eligible.status)
        self.assertTrue(ineligible.success)
        self.assertEqual("waitlisted", ineligible.status)
        self.assertEqual(("learner-1",), offering.snapshot()["enrolled"])
        self.assertEqual(("learner-2",), offering.snapshot()["ineligible_waitlist"])
        self.assertEqual(1, offering.snapshot()["open_seats"])

    def test_full_course_waitlist_duplicate_and_full_capacity(self):
        offering = CourseOffering("C-101", 1)
        self.assertTrue(offering.enroll(Learner("learner-1", True)).success)

        first_waitlist = offering.enroll(Learner("learner-2", True))
        duplicate_waitlist = offering.enroll(Learner("learner-2", True))

        self.assertEqual("waitlisted", first_waitlist.status)
        self.assertEqual("already_waitlisted", duplicate_waitlist.status)
        self.assertEqual(("learner-2",), offering.snapshot()["waitlist"])

    def test_ineligible_may_waitlist_but_is_never_promoted(self):
        offering = CourseOffering("C-101", 1)
        offering.enroll(Learner("learner-1", True))

        result = offering.enroll(Learner("learner-2", False))
        self.assertTrue(result.success)
        self.assertEqual("waitlisted", result.status)

        dropped = offering.drop("learner-1")

        self.assertTrue(dropped.success)
        self.assertEqual(("learner-2",), offering.snapshot()["waitlist"])
        self.assertEqual((), offering.snapshot()["enrolled"])

    def test_drop_promotes_earliest_eligible_without_reordering_other_entries(self):
        offering = CourseOffering("C-101", 1)
        offering.enroll(Learner("learner-1", True))
        offering.enroll(Learner("ineligible-1", False))
        offering.enroll(Learner("eligible-1", True))
        offering.enroll(Learner("ineligible-2", False))
        offering.enroll(Learner("eligible-2", True))

        offering.drop("learner-1")

        snapshot = offering.snapshot()
        self.assertEqual(("eligible-1",), snapshot["enrolled"])
        self.assertEqual(("ineligible-1", "ineligible-2", "eligible-2"), snapshot["waitlist"])

    def test_duplicate_enroll_is_state_preserving(self):
        offering = CourseOffering("C-101", 1)
        offering.enroll(Learner("learner-1", True))

        duplicate = offering.enroll(Learner("learner-1", True))

        self.assertFalse(duplicate.success)
        self.assertEqual("already_enrolled", duplicate.status)
        self.assertEqual(("learner-1",), offering.snapshot()["enrolled"])

    def test_invalid_and_repeated_drops_are_clear_and_state_preserving(self):
        offering = CourseOffering("C-101", 1)
        offering.enroll(Learner("learner-1", True))

        first_drop = offering.drop("learner-1")
        repeated_drop = offering.drop("learner-1")
        invalid_drop = offering.drop("")

        self.assertTrue(first_drop.success)
        self.assertFalse(repeated_drop.success)
        self.assertEqual("not_enrolled", repeated_drop.status)
        self.assertFalse(invalid_drop.success)
        self.assertEqual("invalid_request", invalid_drop.status)
        self.assertEqual((), offering.snapshot()["waitlist"])
        self.assertEqual((), offering.snapshot()["enrolled"])

    def test_prerequisite_must_be_boolean(self):
        for invalid_prerequisite in (1, "False", None, 0):
            with self.subTest(prerequisite=invalid_prerequisite):
                with self.assertRaises(TypeError):
                    Learner("learner-1", invalid_prerequisite)

    def test_snapshot_reports_eligibility_and_waitlist_counts(self):
        offering = CourseOffering("C-101", 1)
        offering.enroll(Learner("eligible-enrolled", True))
        offering.enroll(Learner("eligible-waiting", True))
        offering.enroll(Learner("ineligible-waiting", False))

        snapshot = offering.snapshot()

        self.assertEqual(1, snapshot["eligible_enrolled_count"])
        self.assertEqual(0, snapshot["ineligible_enrolled_count"])
        self.assertEqual(1, snapshot["eligible_waitlist_count"])
        self.assertEqual(1, snapshot["ineligible_waitlist_count"])
        self.assertEqual(2, snapshot["eligible_count"])
        self.assertEqual(1, snapshot["ineligible_count"])

    def test_capacity_validation_and_zero_capacity(self):
        for invalid_capacity in (1.5, "2", None, True, False):
            with self.subTest(capacity=invalid_capacity):
                with self.assertRaises(TypeError):
                    CourseOffering("C-101", invalid_capacity)

        with self.assertRaises(ValueError):
            CourseOffering("C-101", -1)

        offering = CourseOffering("C-101", 0)
        eligible = offering.enroll(Learner("eligible", True))
        ineligible = offering.enroll(Learner("ineligible", False))

        self.assertEqual("waitlisted", eligible.status)
        self.assertEqual("waitlisted", ineligible.status)
        self.assertEqual((), offering.snapshot()["enrolled"])
        self.assertEqual(("eligible", "ineligible"), offering.snapshot()["waitlist"])
        self.assertEqual(0, offering.snapshot()["open_seats"])

    def test_invalid_enrollment_preserves_state(self):
        offering = CourseOffering("C-101", 1)

        result = offering.enroll(Learner("", True))

        self.assertFalse(result.success)
        self.assertEqual("invalid_request", result.status)
        self.assertEqual((), offering.snapshot()["enrolled"])
        self.assertEqual((), offering.snapshot()["waitlist"])

    def test_concurrent_duplicate_enrollment_is_state_preserving(self):
        offering = CourseOffering("C-101", 2)
        barrier = threading.Barrier(11)
        results = []

        def attempt():
            barrier.wait()
            result = offering.enroll(Learner("same-learner", True))
            results.append(result)

        threads = [threading.Thread(target=attempt) for _ in range(10)]
        for thread in threads:
            thread.start()
        barrier.wait()
        for thread in threads:
            thread.join()

        snapshot = offering.snapshot()
        self.assertEqual(("same-learner",), snapshot["enrolled"])
        self.assertEqual((), snapshot["waitlist"])
        self.assertEqual(1, sum(result.status == "enrolled" for result in results))

    def test_concurrent_repeated_drops_have_one_success(self):
        offering = CourseOffering("C-101", 1)
        offering.enroll(Learner("learner-1", True))
        barrier = threading.Barrier(11)
        results = []

        def attempt():
            barrier.wait()
            result = offering.drop("learner-1")
            results.append(result)

        threads = [threading.Thread(target=attempt) for _ in range(10)]
        for thread in threads:
            thread.start()
        barrier.wait()
        for thread in threads:
            thread.join()

        snapshot = offering.snapshot()
        self.assertEqual((), snapshot["enrolled"])
        self.assertEqual((), snapshot["waitlist"])
        self.assertEqual(1, sum(result.status == "dropped" for result in results))

    def test_concurrent_enrollment_never_exceeds_capacity(self):
        offering = CourseOffering("C-101", 3)
        barrier = threading.Barrier(21)
        results = []
        results_lock = threading.Lock()

        def attempt(index):
            barrier.wait()
            result = offering.enroll(Learner(f"learner-{index}", True))
            with results_lock:
                results.append(result)

        threads = [threading.Thread(target=attempt, args=(index,),) for index in range(20)]
        for thread in threads:
            thread.start()
        barrier.wait()
        for thread in threads:
            thread.join()

        snapshot = offering.snapshot()
        self.assertEqual(3, len(snapshot["enrolled"]))
        self.assertEqual(17, len(snapshot["waitlist"]))
        self.assertEqual(20, sum(result.success for result in results))

    def test_concurrent_new_learners_compete_safely_for_last_seat(self):
        offering = CourseOffering("C-101", 1)
        barrier = threading.Barrier(3)
        results = []
        results_lock = threading.Lock()

        def attempt(learner_id):
            barrier.wait()
            result = offering.enroll(Learner(learner_id, True))
            with results_lock:
                results.append(result)

        threads = [
            threading.Thread(target=attempt, args=("learner-a",)),
            threading.Thread(target=attempt, args=("learner-b",)),
        ]
        for thread in threads:
            thread.start()
        barrier.wait()
        for thread in threads:
            thread.join()

        snapshot = offering.snapshot()
        self.assertEqual(1, len(snapshot["enrolled"]))
        self.assertEqual(1, len(snapshot["waitlist"]))
        self.assertEqual(1, snapshot["capacity"])
        self.assertLessEqual(len(snapshot["enrolled"]), snapshot["capacity"])
        self.assertEqual(
            set(snapshot["enrolled"] + snapshot["waitlist"]),
            {"learner-a", "learner-b"},
        )


if __name__ == "__main__":
    unittest.main()
