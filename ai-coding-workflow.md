# AI Coding Workflow

## Goal

This document captures a lightweight AI coding workflow focused on:

- spec-first execution
- evidence-based debugging
- layered verification
- continuous method refinement

It is intentionally minimal. The purpose is to reduce drift, not to control every prompt.

## Core Loop

```text
Idea / Goal
  -> Requirement Doc
  -> UI/UX Doc
  -> Architecture / Technical Doc
  -> Plan Mode or OpenSpec
  -> Implementation
  -> Self-check
  -> Debug
  -> Regression Test
  -> Delivery Summary
  -> Workflow Refinement
```

## Stage 1: Document Convergence

Before coding, align with the AI on three documents:

1. Requirement document
2. UI/UX document
3. Architecture and technical document

Exit criteria:

- goal is clear
- scope is bounded
- non-goals are explicit
- major tradeoffs are visible

## Stage 2: Planning

Feed the converged documents into `plan mode` or `OpenSpec`.

Planning output should include:

- executable tasks
- acceptance criteria
- dependencies
- risks
- constraints

Task sizing rule:

- one task should be small enough for one focused agent session
- avoid mixing multiple independent problems in one task

## Stage 3: Implementation

Implementation rules:

1. one session, one task
2. only provide the context needed for the current task
3. do not claim completion before verification

Expected output:

- code changes
- short explanation of the approach
- verification notes

## Stage 4: Self-check

Before entering debug or final review, run a small self-check pass.

Minimum checklist:

- code matches the task scope
- obvious dead code was not introduced
- related docs or comments remain consistent
- basic lint or type checks pass if available
- core path was manually sanity-checked

## Stage 5: Debug

Debug should be isolated from implementation when possible.

Use a dedicated debug session with evidence only:

- reproduction steps
- expected result
- actual result
- logs and errors
- suspected root cause
- validation plan
- minimal fix
- regression check

Do not debug by broad speculative edits.

## Stage 6: Regression Test

Every important fix or feature should trigger regression thinking.

Questions:

- what was the failure mode?
- what test would catch it next time?
- what nearby behavior might break?

At minimum, re-check:

- original failing path
- one adjacent happy path
- one boundary or error path

## Stage 7: Delivery Summary

Each completed task should end with a short delivery note:

- what changed
- why it changed
- how it was verified
- known risks or follow-ups

This keeps the workflow auditable and easier to refine later.

## Minimal Rules

If using `AGENTS.md` or rules files, keep them small and hard-edged:

1. read requirement, UI/UX, and architecture docs before coding
2. implement one task at a time
3. gather runtime evidence before fixing bugs
4. verify changes before declaring completion
5. report change, reason, and verification

## Refinement Loop

After each meaningful task, capture one or more of:

- what worked well
- what confused the model
- what context was missing
- what check should become standard

Only stable patterns should graduate into a rule, prompt, or skill.
