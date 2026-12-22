
# Bug 1: Parallel State Overwrite

## Symptom
Loan screening results were incomplete. Depending on which parallel branch completed, the final state could contain only one finding instead of both the credit and affordability findings.

## First bad checkpoint
The first incorrect checkpoint was the parallel merge immediately before the `aggregate` node. The combined state did not reliably contain both branch results.

## Root cause
The findings field used ordinary state replacement instead of an append reducer. Parallel node updates were therefore not safely accumulated.

## Fix
Changed the findings field to:

    findings: Annotated[list[str], operator.add]

Each parallel node now returns a list containing its own finding.

## Test added
`test_parallel_results_are_both_preserved`

The test verifies that both credit and debt-to-income findings survive execution.

## Prevention
Define reducers explicitly for shared parallel state fields. Add tests that verify all parallel outputs after merging.
