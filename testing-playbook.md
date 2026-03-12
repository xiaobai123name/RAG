# Testing Playbook

## Goal

Use testing as a delivery gate, not just as a final cleanup step.

This playbook keeps tests proportional to risk and change size.

## Testing Layers

### 1. Static Checks

Use for fast feedback:

- lint
- type check
- format validation
- import or build sanity

Purpose:

- catch low-cost mistakes early

### 2. Unit Tests

Use for:

- pure functions
- utility modules
- business rules
- boundary and error handling

Purpose:

- validate local logic with precision

### 3. Integration Tests

Use for:

- module interactions
- API and service contracts
- database reads and writes
- state transitions across layers

Purpose:

- validate that parts work together

### 4. End-to-End Checks

Use for critical user journeys:

- sign in
- create or edit content
- payment or submission flows
- any path whose failure blocks the product

Purpose:

- validate real workflow behavior

### 5. Regression Tests

Add or update a regression check when:

- a bug is fixed
- a fragile area changes
- a repeated failure pattern appears

Purpose:

- prevent known failures from returning

## Minimum Test Gate Per Task

Each meaningful code change should answer:

1. Did static checks pass?
2. Was the changed logic tested at the right layer?
3. Was the main user path verified?
4. If a bug was fixed, was regression coverage added?
5. Were edge cases considered?

## Test Selection Strategy

Do not try to test everything equally.

Prioritize:

1. critical paths
2. recent changes
3. fragile integrations
4. permission and auth boundaries
5. empty input, invalid input, and failure paths

## AI-Assisted Testing Workflow

When asking an AI agent to help with testing, ask for:

- a risk-based test list
- the smallest useful test additions
- explicit edge cases
- expected failure signals
- exact verification commands if available

The agent should not stop at "tests added". It should explain what those tests protect.

## Post-Debug Test Rule

After any bug fix:

1. rerun the original failing path
2. test one adjacent normal path
3. test one edge or error path
4. add or document a regression check

## Completion Criteria

Testing is complete for a task when:

- the relevant checks were run
- the core behavior was verified
- known failure modes were considered
- the verification result is documented

## Practical Principle

Prefer:

- fewer high-signal tests

Over:

- many shallow tests that do not guard real risk
