# Debug Playbook

## Goal

Debug with evidence, not intuition.

This playbook is designed for a dedicated AI debug session after implementation or when a bug appears during testing.

## Debug Input Contract

Provide the debug agent with:

- issue title
- reproduction steps
- expected behavior
- actual behavior
- error logs or screenshots
- related files or modules
- recent changes if known

If these are missing, gather them first.

## Standard Debug Template

```md
Issue:
Reproduction Steps:
Expected Result:
Actual Result:
Evidence:
Suspected Root Cause:
Validation Plan:
Minimal Fix:
Regression Check:
```

## Debug Rules

1. isolate one issue per session
2. do not mix feature work into bug fixing
3. prefer the smallest fix that explains the evidence
4. confirm the root cause before broad refactors
5. record what proved the fix worked

## Evidence Hierarchy

Prefer direct runtime evidence in this order:

1. reproducible failing steps
2. server or app logs
3. stack traces
4. request and response payloads
5. database state or persisted data
6. code inspection

Code reading helps, but it is not the first source of truth for debugging.

## Debug Workflow

1. reproduce the bug
2. capture the exact failure signal
3. narrow the scope
4. propose one root-cause hypothesis
5. verify the hypothesis
6. apply the minimal fix
7. re-run the failing path
8. run a nearby regression check

## Good Debug Questions

- What exact action causes the failure?
- Is the bug deterministic?
- What changed immediately before this started?
- Which layer is failing: UI, API, state, database, integration?
- What evidence would falsify the current hypothesis?

## Anti-patterns

Avoid:

- changing several files before reproducing the issue
- fixing based on code style guesses alone
- bundling multiple bug fixes in one pass
- claiming success without re-running the failing path
- skipping regression checks after a fix

## Completion Criteria

A debug task is complete only when:

- the bug is reproducible before the fix
- the fix removes the failure
- the likely root cause is explained
- at least one regression check is performed
- the result is documented briefly
