# Validation-only CI — WM-27 / WM-86 / WM-87

The proposed `.github/workflows/validate.yml` validates pull requests targeting `main`, pushes to `main`, and manual runs on GitHub-hosted Ubuntu 24.04. It has only read access, no retained checkout credentials, schedule, secrets, cache action, package publication, deployment or lab access. Obsolete runs of the same change may be cancelled; cancelled or incomplete validation cannot produce a success report.

## Required execution and evidence

The typed runner `scripts/ci_validation.py` requires all fifteen gates: tool identities, workflow policy, locked `npm ci --ignore-scripts`, every application test, server tests with at least 90% statements/branches/functions/lines, every Python test, lint, strict TypeScript checks, browser/server production builds, guarded Helm lint/render (including schema/policy tests in Python), both disposable image builds, and the WM-28 security gate. No threshold or coverage exclusion is relaxed. Tests with pending/todo/skipped results block; missing, duplicate, malformed, stale, failed or cancelled evidence blocks.

Application/server JSON reports, coverage details and subprocess stdout/stderr stay private inside an ephemeral directory with a restrictive umask. Failure diagnostics are fixed codes and never echo rejected arguments, raw tool streams or exception causes. The only uploaded file is the closed `validation.json` success aggregate, retained for 30 days; it contains tested source/commit/lock digests, run identity, a timestamp, exact gate statuses, positive test counts, numeric coverage and closed numeric security counts (including reported Medium/Low findings and explicitly reviewed/excepted totals). No deployable bundle, image, database, cache, volume, environment dump or unrestricted log is uploaded. A failed runner cannot reach the upload step or overwrite an older report. The report writer refuses symlinks and creates a new mode-0600 file exclusively.

Hosted context must identify this repository, an accepted event/ref, GitHub-hosted execution, a numeric run/attempt, and a checkout HEAD matching `GITHUB_SHA`. This local validation of GitHub-provided metadata is not independent proof that a hosted run occurred. Approved actual GitHub execution remains required for acceptance.

## Source identity and privacy

`source_files` hashes current bytes and executable mode bits of tracked and eligible nonignored new source beneath `.github`, `web`, `server`, `shared`, `src`, `scripts`, `tests`, `deploy`, `deployment`, `catalog`, `probes` and `security`, plus root JSON/TypeScript/JavaScript/TOML/HTML and Docker/Git exclusion files. Filenames are length-delimited before content hashes. Changes to dirty/new source or security review policy change the identity. It verifies the identity again after all gates.

Untracked environment/runtime/credential/SQLite/generated output is excluded before reading; protected tracked input causes a fixed refusal. Reviewed `.env.example`/`.env.sample` templates, empty `.gitkeep` sentinels and application source under `web/src/data` remain eligible. Root documentation/Word files are outside the tested executable-source digest; the separate security inventory scans eligible textual documentation. No user file is deleted or excluded from Git by these rules.

## Disposable image boundary

Before any Docker call, both source/private filesystem observations must show at least 10 GiB free. Unknown or insufficient capacity blocks; there is no automatic deletion, expansion or retry against another environment. This minimum is an initial conservative guard, not a measured bound for Docker's backing filesystem or total host memory.

`build_images` is independently callable for approved local verification. It creates a collision-checked random `wm-ci-…` builder with a digest-pinned BuildKit image, never selects it as the default, builds both existing Dockerfiles with `--no-cache --pull --output type=cacheonly`, and exports no deployable image. On success, build failure or partial builder creation it removes only that exact new builder and verifies absence. Cleanup/inventory uncertainty fails explicitly; no global prune or unrelated image removal exists. Hard process termination/cancellation can interrupt cleanup, so the GitHub disposable runner is also the outer lifetime boundary. No application containers are started.

## Verified upstream identities — November 26, 2026

- [checkout v7.0.1](https://github.com/actions/checkout/releases/tag/v7.0.1): `3d3c42e5aac5ba805825da76410c181273ba90b1`.
- [upload-artifact v7.0.2](https://github.com/actions/upload-artifact/releases/tag/v7.0.2): `cf430e030ddbb5b0abf93d22962f4752f3646cd9`.
- [Node 24.16.0](https://nodejs.org/en/blog/release/v24.16.0), bundled npm 11.13.0: Linux x64 tar.xz SHA256 `d804845d34eddc21dc1092b519d643ef40b1f58ec5dec5c22b1f4bd8fabde6c9`.
- [Helm 4.3.2](https://github.com/helm/helm/releases/tag/v4.3.2): Linux amd64 archive SHA256 `d1c0278d46beab79582d7e50f5b3dc206944ba8e577cde618513fd07daa53983`.
- [Gitleaks 8.30.1 release assets](https://github.com/gitleaks/gitleaks/releases/expanded_assets/v8.30.1): Linux x64 archive SHA256 `551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb`.
- [BuildKit 0.35.1](https://github.com/moby/buildkit/releases/tag/v0.35.1), [official image digest metadata](https://hub.docker.com/v2/namespaces/moby/repositories/buildkit/tags/v0.35.1): `moby/buildkit:v0.35.1@sha256:baf6138eb8c37644800c7c913fba051e840ebb9ba13eaf92d92ef9a1712d0b4c`.
- [Ubuntu 24.04 runner inventory](https://raw.githubusercontent.com/actions/runner-images/main/images/ubuntu/Ubuntu2404-Readme.md), observed image `20261116.376.1`: preinstalled Python 3.12.3, Docker client/server 28.0.4, Buildx 0.39.0, Git 2.56.1. Exact runtime checks fail drift rather than silently accepting a newer runner tool.

`install_ci_tools.py` downloads only the three fixed Node/Helm/Gitleaks archives, checks SHA256 before extraction/execution, confines archive paths and links, verifies executable versions and retains no archive. Internal contained npm/npx-style links are allowed; traversal, escaping links and special files are refused. No pipe-to-shell or package-manager installation is used. The preinstalled Python/Docker tools are asserted rather than downloaded.

## Local checks and remaining acceptance

Focused checks use:

```sh
python3 -m unittest discover -s tests -p test_ci_validation.py
python3 -m unittest discover -s tests
```

`WM_TEST_NODE_MODULES` may name an isolated, locked dependency installation when the workspace's dependencies are cloud-evicted. It supplies only the declared `js-yaml` parser for workflow/Helm tests; it does not waive an install gate. The complete CLI intentionally refuses to issue hosted acceptance from a local workstation. Generated fake-runner tests are labeled simulations.

No workflow was dispatched or published, no branch was created, and no Jira/GitHub administration state was changed. [November 29 local readiness](evidence/wm-sprint2-readiness-2026-11-29.json) records fresh application/server/Python/security validation and the current native-image outcome; earlier [November 28 readiness](evidence/wm-sprint2-readiness-2026-11-28.json) remains historical. Both local ARM64 portal/API disposable image builds and exact owned-resource cleanup passed on November 29; this is local readiness to request execution approval. Authored Python tooling/tests pass strict checking; the broader project check retains one unchanged legacy OptionalMemberAccess diagnostic, explicitly disclosed in the receipt. Local source/image evidence remains distinct from the still-unverified hosted positive and attributed negative runs; a locally authored workflow is not complete CI acceptance.
