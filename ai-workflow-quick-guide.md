# AI Workflow Quick Guide

## Core Routing

Use this page to decide which workflow or skill to invoke first.

```text
Many scattered methodology ideas
  -> idea-inbox

Clear feature or project change
  -> plan mode / OpenSpec

Code finished, want to verify quality
  -> test-gatekeeper

Bug or failed test already exists
  -> evidence-based-debugging
  -> test-gatekeeper
```

## Primary Paths

### 1. Methodology Capture

Use when you have many AI coding ideas and do not want to lose them.

Flow:

```text
Raw thoughts
  -> idea-inbox
  -> clustered backlog
  -> strongest ideas promoted to rules / skills / playbooks / OpenSpec
```

### 2. Normal Feature Delivery

Use when you already know what you want to build.

Flow:

```text
Requirement Doc + UI/UX Doc + Architecture Doc
  -> plan mode / OpenSpec
  -> implementation
  -> test-gatekeeper
  -> delivery
```

### 3. Debug-Driven Recovery

Use when a real bug or failing behavior is already visible.

Flow:

```text
Observed bug
  -> evidence-based-debugging
  -> fix
  -> test-gatekeeper
  -> delivery
```

### 4. Test-First Failure Discovery

Use when nothing obvious is broken, but you want to proactively surface problems.

Flow:

```text
Implementation complete
  -> test-gatekeeper
      -> if pass, deliver
      -> if fail, evidence-based-debugging
      -> test-gatekeeper again
      -> deliver
```

## Skill Selection Rules

### `idea-inbox`

Use when:

- you have many loose ideas
- ideas are methodological rather than product-specific
- you want capture before judgment
- you want to turn strong ideas into later artifacts

Do not use when:

- the work is already a clear project change ready for planning

### `evidence-based-debugging`

Use when:

- a bug exists now
- a test already failed
- behavior is wrong and root cause is unknown

Choose mode:

- light mode for small, local, reproducible bugs
- full mode for intermittent, cross-module, async, stateful, or higher-risk failures

### `test-gatekeeper`

Use when:

- implementation is done
- you want proactive failure discovery
- a bug was fixed and needs regression-aware verification
- you are near merge, release, or handoff

## Working Rule

All bug fixes should exit through testing.

```text
debug is for explanation and repair
testing is for confidence and release gating
```

## Minimal Daily Use

If you want the smallest practical routine, use this:

```text
many ideas -> idea-inbox
clear build task -> OpenSpec / plan mode
after code -> test-gatekeeper
if test fails -> evidence-based-debugging
after fix -> test-gatekeeper again
```
