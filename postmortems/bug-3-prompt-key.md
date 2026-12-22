
# Bug 3: Incorrect Prompt State Key

## Symptom
The explanation node generated incomplete reasoning because the risk information was missing from its prompt.

## First bad checkpoint
The first bad checkpoint was the `explanation` node output, where the generated rationale lacked the calculated risk summary.

## Root cause
The prompt template referenced an incorrect state key instead of `risk_summary`. The missing value silently became an empty string.

## Fix
Updated the prompt formatting to read:

    risk_summary=state.get("risk_summary", "")

The explanation now receives the actual risk information.

## Test added
`test_explanation_uses_risk_summary`

The test verifies that the generated rationale includes the credit score, risk score and findings.

## Prevention
Validate required prompt variables before execution. Add tests that check the actual rendered prompt rather than only checking whether a node completed.
