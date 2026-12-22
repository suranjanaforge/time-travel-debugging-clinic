
# Bug 2: Incorrect Borderline Routing

## Symptom
Applications at the risk-score boundary were sent to the wrong screening branch, resulting in incorrect decisions.

## First bad checkpoint
The first bad checkpoint was the `aggregate` checkpoint, where the risk score was calculated and the conditional routing decision was made.

## Root cause
The routing condition used an incorrect comparison operator. The borderline threshold was excluded from the manual-review branch.

## Fix
The routing condition now uses:

    elif score <= 60:
        return "review"

Scores up to and including 60 are sent for manual review.

## Test added
`test_borderline_application_goes_to_review`

The test checks that a risk score of exactly 60 is routed to manual review.

## Prevention
Test threshold boundaries explicitly, including values immediately below, exactly at, and immediately above every routing threshold.
