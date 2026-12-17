---
name: de-slop
description: >-
  Review code, tests, documentation, configuration, generated artifacts, UI,
  and copy for removable maintenance cost or user-facing noise. Use for de-slop
  reviews, redundant or low-value tests, SDK tests, literal-copy tests, dead
  code, unnecessary abstractions, speculative compatibility, stale UI,
  decorative horizontal dividers or colored-left-border callouts, duplicate
  sources of truth, redundant or misleading copy, or requests to identify what
  should be removed. Every test must catch a plausible regression in behavior
  owned by this codebase; if no realistic bug is uniquely caught, recommend
  deletion or do not add the test. Review only by default; modify the target
  only when explicitly asked to fix it. Not for general drafting, UI redesigns,
  or AI-authorship detection.
license: MIT
allowed-tools: Bash, PowerShell
---

# De-slop

Find maintenance cost and user-facing noise that do not earn a current durable
requirement or an observable user benefit. Default to review without modifying
the target. An explicit fix request permits only finding-scoped deletion or
simplification, not a redesign or general rewrite.

Evidence decides; age, style, line count, and resemblance to AI output do not.

## Work within the current host

In coding hosts, inspect the repository and use the workflow below. In Microsoft
365 Copilot or another host without repository tools, review supplied code,
tests, prose, or UI evidence only. Do not infer unused code or redundant tests
without the relevant callers, requirements, and coverage; request missing
context or withhold the finding. Do not claim repository-wide or rendered-UI
verification from excerpts. The `allowed-tools` metadata grants no tools.

If fixes are authorized but no file-editing tool is available, return a proposed
patch or revised passage, not a claim that files changed or checks ran.

Preserve security, validation at trust boundaries, accessibility, error
handling that prevents data loss, and behavior backed by a demonstrated current
requirement. Simpler but wrong is not de-slopped.

## Tests must catch our bugs

Ask of every test:

> What plausible bug in our code would this catch?

A useful test would fail for a realistic regression in behavior this codebase
owns, while the rest of the suite could still pass. If there is no concrete
answer, delete the test or do not add it.

A test earns its cost when it protects at least one of these:

- a known regression;
- a nontrivial transformation or decision owned by this codebase;
- a security or trust boundary;
- error handling whose failure would be externally meaningful;
- a compatibility boundary this product intentionally supports;
- persistence, migration, or data-loss risk;
- a durable user-visible, accessibility, legal, or protocol contract.

Tests are slop when they:

- re-prove documented SDK, library, or framework behavior;
- assert a constant or literal equals itself, including ordinary website copy
  with no durable wording contract;
- mirror implementation branches, mocks, helper calls, or internal data
  structures instead of externally meaningful behavior;
- test compiler or type-system guarantees, trivial getters, setters,
  constructors, generated code, or framework defaults;
- snapshot or enumerate output merely because it exists, with no named product
  or user invariant;
- duplicate stronger integration or contract coverage;
- memorialize deleted features, migrations, incidents, or named historical
  artifacts;
- require production abstractions, hooks, options, or registries solely to make
  trivial tests possible.

For a third-party SDK, test our adapter, configuration, serialization, version
boundary, or deployment interaction only when it could realistically break.
Do not call a documented SDK with `x`, assert the guaranteed `y`, and pretend
that tests our product.

For user-facing copy, test semantic behavior, accessibility, required legal
wording, or a protocol contract. Do not test that a string assigned `"cat"`
still equals `"cat"` or pin ordinary prose to its current literal.

## Audit the rest

Inspect the requested artifact and relevant code, callers, tests, documentation,
configuration, generated output, rendered UI, and focused history. Establish
the user's task and current requirements. Do not infer a requirement from the
mere existence of code, a comment, a test, or an old incident.

Find evidence for deletion:

- historical tombstones and named exceptions preserving deleted or legacy
  behavior;
- duplicate metadata, manifests, sources of truth, and hand-maintained
  generated data;
- abstractions, profiles, options, registries, fallbacks, and compatibility
  paths with no real variation, verified ecosystem, or current consumer;
- comments and documentation whose only purpose is to explain unnecessary
  code;
- internal implementation details, catalog history, redundant instructions,
  or stale static values exposed as if users need them;
- UI elements and instructions that consume attention without helping a user
  understand state or take action.

Trace each candidate to current callers and behavior. Future-proofing,
speculative compatibility, and "we might need it" are not requirements.

## UI must help the user

Inspect the rendered UI and relevant states when available. If only source is
available, say so and limit findings to what it establishes. Check responsive
visibility and accessibility roles before calling labels or containers
redundant. Trace status indicators to their data and behavior before calling
them fake; a static value alone does not establish deception.

Look for titles or eyebrow labels that repeat their context, unnecessary nested
containers, repeated horizontal dividers, and colored-left-border callouts that
add no useful grouping. Check whether icons, motion, and status badges explain
an action or real state, and whether implementation details belong in task-facing
copy. These are candidates, not automatic findings.

Prefer spacing and typography over excessive rules and boxed sections. Preserve
meaningful status, progress motion, non-color cues, accessible names, keyboard
focus, contrast, and truthful privacy or safety disclosures. Keep borders and
color cues that communicate hierarchy, state, interaction, or grouping. Respect
the existing brand and useful information density; do not exchange one template
for another.

## Copy must earn its space

Quote the passage and identify its concrete cost: does it mislead, repeat
information without a purpose, obscure an action, or confuse concepts? Inspect
empty hype, rhetorical scaffolding, repeated explanations, inconsistent terms
for a confirmed single concept, and formatting that adds no meaning. A familiar
sentence pattern is not enough to justify a finding.

Preserve the author's voice, facts, uncertainty, useful repetition and contrasts,
distinct domain terms, exact identifiers, contract-bound strings, and required
wording. Do not impose a word blacklist, guess AI authorship, or invent claims,
examples, or numbers. Missing support does not prove a claim false or disposable:
flag it for verification and leave it intact unless evidence or explicit
direction supports changing it.

Authorized copy fixes may delete or minimally rephrase specific passages, not
rewrite the whole document. General documentation drafting and revision belong
to a dedicated skill such as technical-writing when available; it is not a
dependency of this skill.

## Report

Report only high-confidence findings with a concrete maintenance or user-attention
cost. If the evidence does not justify deletion or simplification, do not invent
a finding. If no high-confidence waste exists, say so without manufacturing
refinement suggestions.

Rank findings by removable maintenance burden or user-attention cost. For each
one state:

- **What exists:** cite the file, line, caller, history, test, or rendered UI.
- **Why it does not earn its cost:** explain the concrete cost and why it adds
  no needed behavior or information. For a test, answer the plausible-bug
  question directly.
- **Smallest safe change:** propose deletion or in-place simplification,
  including dependent tests, docs, configuration, generated artifacts, and UI
  that become unnecessary.
- **What must remain:** identify any behavior or boundary that still needs
  protection.

## When fixes are authorized

Remove the shared cause, not one symptom. When an abstraction exists only for a
worthless test, delete both. When code exists only to support an obsolete
exception, delete the exception, code, tests, docs, configuration, generated
artifacts, and UI exposure together.

Verify changes against the findings, not a style score. Re-check affected
references and run relevant existing checks for code, test, or configuration
removals. Inspect changed UI and affected states or interactions when possible.
For copy, check that no facts, qualifiers, requirements, or distinctive voice
were lost or added. State unavailable or unrun checks; do not claim rendered
verification from source inspection alone.
