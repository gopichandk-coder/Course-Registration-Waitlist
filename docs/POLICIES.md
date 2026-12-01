# Waitlist Promotion Policies

The service implements **one** of the following policies consistently. It does not change policies at runtime.

## Skip Policy - Implemented

When a seat opens, scan the waitlist from the front.

- Skip an ineligible learner.
- Leave that learner in its existing queue position.
- Continue to the next learner.
- Promote the earliest eligible learner.
- Remove only the promoted learner.

Example: queue `[eligible-A, ineligible-B, eligible-C]` becomes `[ineligible-B, eligible-C]` after promoting `eligible-A`.

This policy makes the earliest eligible learner promotable and does not discard or reorder ineligible learners.

## Retain Policy - Not Implemented

When a seat opens, inspect the learner at the front.

- If the front learner is eligible, promote it.
- If the front learner is ineligible, leave the learner at the front and do not promote anyone behind it.
- Promotion remains blocked until the front learner becomes eligible or is removed.

Example: queue `[ineligible-B, eligible-C]` leaves both learners waiting. Eligible-C cannot be promoted while ineligible-B remains first.

## Active Project Policy

This project uses the **Skip Policy**. Ineligible learners are recorded on the waitlist, including when seats are available. They remain waiting indefinitely and in their relative positions, do not consume seats, and are never promoted unless their current learner record becomes eligible.
