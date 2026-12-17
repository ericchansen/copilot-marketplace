# M365 packaging pilot

This repository keeps one canonical skill source and adds thin native M365
app-package wrappers. It does not turn its GitHub marketplace into an M365 registry.

| Plugin | M365 package | Runtime compatibility |
| --- | --- | --- |
| technical-writing | Included | Not yet verified |
| foundry-image-gen | Excluded; depends on a GitHub extension | Not claimed |
| All other plugins | Excluded from this pilot | Not assessed |

The technical-writing skill now distinguishes repository-capable coding hosts
from hosts where only supplied text or accessible sources are available.
Bundling references does not prove that M365 can load them. The skill must report
unavailable evidence rather than pretend to read repositories or save files.
Its `allowed-tools` metadata does not install or provide shell capabilities.

## Build and checks

Use Python 3.13+ and Git:

```text
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests
python scripts/build.py
python scripts/validate.py
python scripts/mock_release.py
```

The build copies exact bytes from
`plugins/technical-writing/skills/technical-writing/`, generates required PNG
icons, and produces its ZIP plus `build-info.json` in ignored `build/`.
No other plugin, GitHub extension, MCP configuration, or tenant state is included.
The wrapper version must match the plugin version. Keep its app ID stable for
future updates to the same deployment; forks need their own identities.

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

This wrapper adds no backend or telemetry. Source is covered by the repository's
[MIT license](../LICENSE), without warranty. Text and files supplied to Copilot
remain subject to that host's data handling, licensing, and tenant policies.
