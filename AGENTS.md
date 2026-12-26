# AGENTS.md — Quórum Risk | Engineering governance

**Protocol version:** 1.0.0  
**Scope:** Entire repository and all contributors, human or automated.

## 1. Authority and source of truth

- GitHub is the authoritative technical record: default branch, issues, pull requests, commits, checks, releases and deployment history. Chat transcripts and local copies are not authoritative.
- Every contributor must read this file and inspect the current default branch, relevant issues, open PRs and deployment state before modifying code.
- Treat prior approved behavior as a contract. Do not redo completed work merely because a different agent implemented it.
- The project owner determines scope and publication authority. No agent has exclusive ownership of the repository or implicit permission to make unrelated changes.
- Follow higher-priority security and platform requirements. Never bypass permission prompts or required reviews.

## 2. Work intake and ownership

Use one GitHub issue for each independently deliverable task, with:

- Goal and scope; explicit exclusions.
- Acceptance criteria and affected components.
- Current owner (one developer), status and dependencies.
- Base commit, working branch and linked PR once available.

Use statuses Backlog, Ready, In progress, Review, Blocked, Done. Prefer GitHub labels or a Project board when configured; otherwise record status in the issue. Before writing, claim the issue with a comment identifying the active contributor and branch. If an issue or PR already covers the scope, use it; do not create a duplicate. If another developer is active, do not modify its branch or overlapping files without coordination. Separate nonoverlapping work may proceed in parallel.

An explicit handoff releases ownership. A different contributor can then resume the existing branch or create a successor from its latest commit if necessary. Never assume a silent or rate-limited contributor has relinquished its work.

## 3. Branching and commits

- The default branch is the production source. Start new work from its verified latest commit; do not branch from a stale local copy.
- Use one task branch, e.g. `feat/123-lead-validation`, `fix/124-contrast`, `docs/125-governance`, `chore/126-ci`. Existing branches are valid; do not rename them merely for conformity.
- Commit small, reversible changes. Use descriptive Conventional Commit prefixes: feat, fix, docs, refactor, test, chore, perf. Explain the reason where it is not obvious.
- Before each write, re-fetch the relevant file/blob SHA or working tree status. Before a merge, recheck the base, head, diff and conflicts. Never overwrite concurrent changes.
- Do not force-push, reset shared branches, rewrite history or delete another contributor's work without explicit authorization.
- Use the authorized corporate GitHub identity. Do not commit private identifiers, personal email addresses, credentials, tokens, lead lists or private document links.

## 4. Pull requests and review

All changes go through a PR, including documentation. Draft while incomplete. Link the relevant issue using its number; close it only when the acceptance criteria are met.

PR description:

1. Objective and linked issue.
2. Scope and files changed; unrelated changes explicitly excluded.
3. Before/after evidence where relevant.
4. Tests actually executed, environment and results; distinguish simulated tests from production tests.
5. Security/privacy, accessibility and compatibility impact as applicable.
6. Deployment dependencies, rollback procedure and unresolved blockers.
7. Handoff status and publication approval, when required.

Review the complete diff, not only its title or summary. Prefer independent review by another developer when available; if unavailable, document the self-review and do not claim independent review. Do not merge with unresolved conflicts, failing required checks, unverified critical functionality or missing publication approval. Respect repository protections and use the configured merge strategy; do not circumvent checks. Approval for one change does not authorize unrelated changes.

## 5. Versioning and releases

Use Semantic Versioning for meaningful software releases: MAJOR for breaking changes, MINOR for compatible new functionality, PATCH for compatible corrections. Documentation-only changes normally do not require an application release. Establish the first baseline version from the actual validated product; do not invent prior releases or backdate tags.

- Inspect existing tags and releases before proposing a new version.
- A release tag (`vMAJOR.MINOR.PATCH`) must point to the exact validated commit on the default branch. Never move an existing release tag.
- Release notes identify linked PRs, user-visible changes, migration requirements, known limitations, tests and deployment evidence.
- GitHub deployment history records what was published; a successful merge is not proof of a successful deployment.
- Confirm CI and the live site after each release. Preserve the known-good commit for recovery.
- Roll back through a reviewed revert PR, unless an explicitly authorized incident procedure requires otherwise. Do not erase history.
- If the deployed version cannot be verified, report it as unverified, not released.

## 6. Product invariants

- Preserve approved content, URLs, services, technical cases and working features unless the task explicitly changes them.
- The free data-quality check processes files locally. Never transmit analyzed files, rows, column names, file names or financial results to a lead or analytics endpoint.
- Export and copy controls require a confirmed voluntary email registration and privacy acceptance. Name and company are optional; marketing consent is separate and optional. Never collect unsent field contents. Client-side gating is an interface constraint, not a security boundary.
- Confirm the registration service and storage use the authorized corporate environment. Do not expose private records, ownership inventories, keys or credentials in the public repository.
- Analytics must use authorized corporate properties, respect applicable consent, exclude personal data and avoid raw query strings or unreviewed referrers. Record meaningful aggregate events. A meeting-link click is not a confirmed meeting or sale.
- Do not add new spending, third-party integrations, external data transfers or manual service obligations outside the approved scope.

## 7. Quality gates and deployment

For changes affecting site behavior, verify relevant desktop and mobile scenarios, normal and failure flows, input validation, accessibility, keyboard navigation, browser console errors, and privacy/data flow. Test changes to export gating using synthetic input and clearly labeled test records. Do not create real prospects during testing. For documentation-only changes, verify formatting, scope and absence of private information.

Record the actual commit and checks. Use GitHub Actions for repeatable automated checks when configured; do not imply missing automation already exists. A task is Done only when its acceptance criteria have been checked, its PR merged if applicable, and its deployment and required production smoke tests verified. Otherwise record the exact remaining blocker.

## 8. Handoff and phase gates

At the end of each work session, update the issue or PR with:

- **EXECUTED:** what changed.
- **EVIDENCE:** branch, commit, PR, check and deployment links as applicable.
- **BLOCKER:** exact dependency or authorization; distinguish missing access from a technical defect.
- **NEXT:** one actionable next step, and whether ownership is released.

Use the existing PR to transfer unfinished work. The next contributor must resume from the recorded commit and verify the state before continuing. Keep private operational details only in approved private corporate storage.

Development sequence: validate functional capture and measurement first; then approved visual redesign in an independent branch; then SEO and AI-search improvements. Do not start an unrelated phase to avoid resolving an existing blocker.

## 9. Governance maintenance

The project owner or authorized maintainer approves material changes to this protocol. Change it through a dedicated PR and increment its protocol version for substantive revisions. Do not weaken safety, review or privacy rules as a side effect of feature work.

Where repository settings and plan permit, recommend required PR review, required status checks, blocked force-pushes/deletions on the default branch, and restricted publication access. Do not claim these controls are enforced until settings are verified; do not change administrative permissions or branch protection without explicit authorization.

Use GitHub capabilities proportionately: issues for ownership, PRs for changes, Actions for checks, releases/tags for validated versions, and a board or milestones for progress if they are available. Avoid creating administrative work that does not contribute to a deliverable.
