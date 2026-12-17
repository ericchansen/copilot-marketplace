# M365 packaging pilot

This repository keeps one canonical skill source and adds thin native M365
app-package wrappers. It does not turn its GitHub marketplace into an M365 registry.

## Plugin inventory

All 16 plugins were reviewed for a useful workflow without assuming local
tools. Six are opted in below. **M365 runtime compatibility is unverified for
every included package**, including access to companions. This targets the
[Cowork skills package format](https://learn.microsoft.com/en-us/copilot/cowork/cowork-plugin-development),
not every Microsoft 365 Copilot experience. Packaging is not installation,
publication, admin approval, or evidence that a workflow executes in M365.

| Canonical skill | Package | Useful scope or exclusion reason |
| --- | --- | --- |
| [api-reverse-engineer](../plugins/api-reverse-engineer/skills/api-reverse-engineer/SKILL.md) | Excluded | Core capture/replay requires an authorized local CDP connection, Node.js, and protected capture storage. |
| [azure-doctor](../plugins/azure-doctor/skills/azure-doctor/SKILL.md) | Excluded | Core diagnosis and repair require repository, CLI/pipeline, subscription, and runtime access. A generic advice-only rewrite would lose that workflow. |
| [clean](../plugins/clean/skills/clean/SKILL.md) | Excluded | Performs local Git checkout, pull, branch deletion, and pruning. |
| [de-slop](../plugins/de-slop/skills/de-slop/SKILL.md) | Included | Review supplied code, tests, prose, or UI evidence; withhold deletion findings that need unavailable callers or requirements. No repository-wide or rendered-UI claim. |
| [doc-generator](../plugins/doc-generator/skills/doc-generator/SKILL.md) | Excluded | Actual PDF/DOCX output depends on local Python packages, filesystem access, and Playwright/browser rendering. |
| [edge-browser](../plugins/edge-browser/skills/edge-browser/SKILL.md) | Excluded | Establishes local Edge/CDP profiles and human-approved desktop connections. |
| [foundry-image-gen](../plugins/foundry-image-gen/skills/foundry-image-gen/SKILL.md) | Excluded | Requires the bundled GitHub Node extension, local output handling, and configured Foundry inference tools. |
| [git-code-review](../plugins/git-code-review/skills/git-code-review/SKILL.md) | Included | Advisory review of supplied diffs and supporting code; no repository access, sub-agent pass, test execution, automatic fix, or ship approval implied. |
| [git-commit](../plugins/git-commit/skills/git-commit/SKILL.md) | Excluded | Stages, commits, rebases, and pushes actual Git history. |
| [git-safety-scan](../plugins/git-safety-scan/skills/git-safety-scan/SKILL.md) | Excluded | Must inspect actual staged/commit content and the user's local custom blocklist before publication; reviewing pasted text cannot establish that gate. |
| [github-writer](../plugins/github-writer/skills/github-writer/SKILL.md) | Included | Draft sanitized, structured Markdown for PRs, issues, and comments; no shell, account verification, or GitHub publication assumed. |
| [meeting-transcription](../plugins/meeting-transcription/skills/meeting-transcription/SKILL.md) | Excluded | Core local transcription/diarization needs PowerShell, CUDA, media tools, gated models, and speaker-review files. |
| [pr-review-address](../plugins/pr-review-address/skills/pr-review-address/SKILL.md) | Excluded | Requires actual Git rebasing/fixups, GitHub threads, writes, and CI verification. |
| [technical-writing](../plugins/technical-writing/skills/technical-writing/SKILL.md) | Included | Draft, review, or revise supplied text and accessible sources; propose text when editing tools are absent. |
| [ti-2026-fantasy-advisor](../plugins/ti-2026-fantasy-advisor/skills/ti-2026-fantasy-advisor/SKILL.md) | Included | Existing heuristic fallback for supplied banner state when helper/browser/Node/real data are unavailable; not exact EV or current-roster validation. |
| [visor](../plugins/visor/skills/visor/SKILL.md) | Included | Conditional comparison of supplied listings and deal terms without API keys or Python; missing evidence keeps listings as leads, not verified buy recommendations. |

Coding-host workflows and existing GitHub/Claude/Codex installs are retained.
`allowed-tools` supplies no capabilities. If a required companion cannot be
read, the skills request its content rather than inventing evidence or claiming
to have run tools.

Visor retains its [account-access restrictions](../plugins/visor/skills/visor/references/account-state.md)
and [URL, title/history, recall, and inspection gates](../plugins/visor/skills/visor/references/evidence-gates.md).
The TI package preserves both MIT notices and its
[data-license boundary](../plugins/ti-2026-fantasy-advisor/skills/ti-2026-fantasy-advisor/tools/vendor/README.md):
no external match dataset is bundled, and synthetic test fixtures are never
valid recommendation data.

## Build and checks

Use Python 3.13+ and Git:

```text
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests
python scripts/build.py
python scripts/validate.py
python scripts/mock_release.py
```

The [builder](../scripts/build.py) selects only wrappers under `m365/`, copies
current exact bytes of **Git-tracked** canonical files from each matching
`plugins/<name>/skills/<name>/`, and generates required PNG icons. It rejects
symlinks/path escapes and missing tracked files; untracked files and ignored
caches or local credentials are not copied. Stage intentional new canonical
resources before building. The ZIPs and `build-info.json` go to ignored `build/`.
No excluded plugin resources, GitHub extension, MCP configuration, or tenant
state is included. Bundled scripts are resources, not an installed runtime or
permission to execute them.

The [documented companion caps](https://learn.microsoft.com/en-us/copilot/cowork/cowork-plugin-development#companion-file-limits)
are enforced per skill: 20 files, 5 MB each, 10 MB total (the builder uses
conservative decimal MB). Current companion counts, excluding `SKILL.md`, are
six for technical-writing, five for visor, thirteen for TI, and zero for the other
three packages. All are below the caps. The
[package tests](../tests/test_m365_packages.py) compare every ZIP resource with
its tracked canonical bytes and cover untracked-file exclusion, deterministic
output, cap rejection, and altered-artifact rejection.

Each wrapper version must match its plugin version. Keep all six sample app
IDs stable for future updates to the same deployment; forks need their own
identities. The existing technical-writing app ID is unchanged.

Validation retrieves public JSON schemas and checks manifests and catalog
references, without tenant credentials. This is not service validation, a
behavioral evaluation, or proof of M365 runtime support. Existing marketplace,
Claude, Codex, and plugin checks remain in place.

Tagged releases attach the ZIP and source/version/hash provenance. A release
artifact is not an installed app. Installation or distribution through the
[M365 routes](https://learn.microsoft.com/en-us/copilot/cowork/cowork-plugin-development)
requires separate authorization and host-specific validation.

## CI/CD mock

The M365 workflow builds an artifact, downloads the same bytes in a separate
job, verifies the hash and app identity, then illustrates personal testing
followed by organization-catalog review. Every outcome is marked simulated or
not performed. No tenant operations, credentials, legal acceptance, or real
GitHub deployment records are configured.

Before any real promotion, require an authorized personal test deployment,
runtime evidence, then a separately authorized catalog submission and admin
review. Use trusted releases, protected credentials, least privilege and stable
app identities/versions. Never expose credentials to PR jobs or retry uncertain
mutations automatically.

[WIQD pipeline guidance](https://microsoft.github.io/wiqd/getting-started/ci-cd-pipelines/)
can inform later implementation. Its
[authentication reference](https://microsoft.github.io/wiqd/getting-started/ci-cd-authentication/)
documents delegated credentials, not app-only/OIDC, and says refresh-token
mode is development work, not released or fully validated. Qualify an exact
released CLI and tenant policy before enabling any live step.

## Privacy and terms

These wrappers add no backend or telemetry. Source is covered by the repository's
[MIT license](../LICENSE) and the bundled TI license notices, without warranty.
Text and files supplied to Copilot
remain subject to that host's data handling, licensing, and tenant policies.
