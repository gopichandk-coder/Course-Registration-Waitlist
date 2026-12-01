"""Bounded in-memory course-registration service for one course offering."""

from dataclasses import dataclass, field
from threading import RLock
from typing import Dict, List


@dataclass(frozen=True)
class Learner:
    learner_id: str
    completed_courses: frozenset[str] = field(default_factory=frozenset)
    prerequisitePassed: bool | None = None

    def __post_init__(self) -> None:
        if isinstance(self.completed_courses, bool):
            object.__setattr__(self, "prerequisitePassed", self.completed_courses)
            object.__setattr__(self, "completed_courses", frozenset())

        if isinstance(self.completed_courses, str):
            raise TypeError("completed_courses must be an iterable of course IDs, not a string")

        if not isinstance(self.completed_courses, frozenset):
            try:
                object.__setattr__(self, "completed_courses", frozenset(self.completed_courses))
            except TypeError:
                raise TypeError("completed_courses must be an iterable of course IDs")

        if self.prerequisitePassed is not None:
            if not isinstance(self.prerequisitePassed, bool):
                raise TypeError("prerequisitePassed must be a boolean")

    def has_completed(self, course_id: str) -> bool:
        if self.prerequisitePassed is not None:
            return self.prerequisitePassed
        return course_id in self.completed_courses


@dataclass(frozen=True)
class RegistrationResult:
    success: bool
    status: str
    message: str


class CourseOffering:
    """Manage enrollment and waitlisting for a single course offering."""

    def __init__(self, offering_id: str, capacity: int, prerequisite_course: str = "C-101") -> None:
        if not offering_id:
            raise ValueError("offering_id must not be empty")
        if isinstance(capacity, bool) or not isinstance(capacity, int):
            raise TypeError("capacity must be an integer")
        if capacity < 0:
            raise ValueError("capacity must be zero or greater")

        self.offering_id = offering_id
        self.capacity = capacity
        self.prerequisite_course = prerequisite_course
        self._lock = RLock()
        self._learners: Dict[str, Learner] = {}
        self._enrolled: List[str] = []
        self._waitlist: List[str] = []

    def register_learner(self, learner: Learner) -> None:
        """Add or replace a learner's prerequisite state for this process."""
        if not learner.learner_id:
            raise ValueError("learner_id must not be empty")
        with self._lock:
            self._learners[learner.learner_id] = learner

    def enroll(self, learner: Learner) -> RegistrationResult:
        """Enroll an eligible learner with space; otherwise record the learner on the waitlist."""
        if not learner.learner_id:
            return RegistrationResult(False, "invalid_request", "learner_id must not be empty")

        with self._lock:
            self._learners[learner.learner_id] = learner

            if learner.learner_id in self._enrolled:
                return RegistrationResult(False, "already_enrolled", "learner is already enrolled")

            if learner.learner_id in self._waitlist:
                return RegistrationResult(False, "already_waitlisted", "learner is already waitlisted")

            if len(self._enrolled) < self.capacity:
                if not learner.has_completed(self.prerequisite_course):
                    self._waitlist.append(learner.learner_id)
                    return RegistrationResult(
                        True,
                        "waitlisted",
                        "learner does not satisfy prerequisite; added to the ineligible waitlist",
                    )
                self._enrolled.append(learner.learner_id)
                return RegistrationResult(True, "enrolled", "learner enrolled")

            self._waitlist.append(learner.learner_id)
            return RegistrationResult(True, "waitlisted", "learner added to the waitlist")

    def drop(self, learner_id: str) -> RegistrationResult:
        """Drop an enrolled learner and promote the earliest eligible waitlisted learner."""
        if not learner_id:
            return RegistrationResult(False, "invalid_request", "learner_id must not be empty")

        with self._lock:
            if learner_id not in self._enrolled:
                if learner_id in self._waitlist:
                    return RegistrationResult(False, "not_enrolled", "waitlisted learner cannot be dropped")
                return RegistrationResult(False, "not_enrolled", "learner is not enrolled")

            self._enrolled.remove(learner_id)
            return self._promote_waitlisted()

    def snapshot(self) -> Dict[str, object]:
        """Return a read-only summary suitable for inspection and tests."""
        with self._lock:
            eligible_waitlist = tuple(
                learner_id
                for learner_id in self._waitlist
                if learner_id in self._learners
                and self._learners[learner_id].has_completed(self.prerequisite_course)
            )
            ineligible_waitlist = tuple(
                learner_id
                for learner_id in self._waitlist
                if learner_id in self._learners
                and not self._learners[learner_id].has_completed(self.prerequisite_course)
            )
            eligible_enrolled = tuple(
                learner_id
                for learner_id in self._enrolled
                if learner_id in self._learners
                and self._learners[learner_id].has_completed(self.prerequisite_course)
            )
            ineligible_enrolled = tuple(
                learner_id
                for learner_id in self._enrolled
                if learner_id in self._learners
                and not self._learners[learner_id].has_completed(self.prerequisite_course)
            )
            return {
                "offering_id": self.offering_id,
                "capacity": self.capacity,
                "prerequisite_course": self.prerequisite_course,
                "enrolled": tuple(self._enrolled),
                "waitlist": tuple(self._waitlist),
                "open_seats": max(0, self.capacity - len(self._enrolled)),
                "eligible_enrolled_count": len(eligible_enrolled),
                "ineligible_enrolled_count": len(ineligible_enrolled),
                "eligible_waitlist": eligible_waitlist,
                "ineligible_waitlist": ineligible_waitlist,
                "eligible_waitlist_count": len(eligible_waitlist),
                "ineligible_waitlist_count": len(ineligible_waitlist),
                "eligible_count": len(eligible_enrolled) + len(eligible_waitlist),
                "ineligible_count": len(ineligible_enrolled) + len(ineligible_waitlist),
            }

    def _promote_waitlisted(self) -> RegistrationResult:
        for index, learner_id in enumerate(self._waitlist):
            learner = self._learners.get(learner_id)
            if learner is not None and learner.has_completed(self.prerequisite_course):
                if len(self._enrolled) < self.capacity:
                    del self._waitlist[index]
                    self._enrolled.append(learner_id)
                    return RegistrationResult(True, "dropped", "learner dropped and eligible learner promoted")

        return RegistrationResult(True, "dropped", "learner dropped; no eligible learner available for promotion")
