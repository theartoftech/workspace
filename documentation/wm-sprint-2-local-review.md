# WM Sprint 2 — local review record

> Historical snapshot: the record below captures the initial November 26 run, before dependency/signature remediation and the explicit axe-core review. Current [November 29 readiness](evidence/wm-sprint2-readiness-2026-11-29.json) records fresh local verification and the final native-image status; [November 28 readiness](evidence/wm-sprint2-readiness-2026-11-28.json) remains a separate historical snapshot. Both local disposable image builds and exact cleanup passed on November 29; the candidate is ready to request execution approval and hosted acceptance remains open.

November 26, 2026. Local implementation is ready for code review. Sprint acceptance remains open: the real security gate is blocked, disposable image verification is incomplete, and no hosted workflow has run. Jira remains unchanged; sprint 79 is future and its stories/subtasks are To Do.

The [sanitized verification receipt](evidence/wm-sprint2-local-2026-11-26.json) contains source identities, actual results, failure cases, finding locations without matched values, and remaining limits.

## Implemented scope

- **WM-22 / WM-76–77:** typed metadata-only target and protected-reference guards, fresh reinspection, immutable candidate/chart/values/image identity, exact release/run ownership, bounded failures and one-use fake dispatch. [Contract and native limits](release-target-guards.md).
- **WM-27 / WM-86–87:** pinned validation-only GitHub Actions workflow, verified tool installer, complete required-evidence checks, source/commit/lock/run binding, private subprocess diagnostics, one sanitized 30-day aggregate, and disposable builder cleanup/capacity guards. [Workflow and tool identities](ci-validation.md).
- **WM-28 / WM-88–89:** complete locked npm inventory/audit and license policy, explicit reviewed-record validation, repository text-signature scanning, stale-result invalidation, scanner/source integrity checks and canary suppression. Actual policy approval/exception arrays are empty. [Security contract](ci-security.md).
- Reconciled the threat model's stale blanket assumptions with accepted CI, storage/resource, recovery and budget decisions, retaining execution and runtime verification gates.

Tests preceded production implementation. Additional failing regressions drove fixes for malformed guard inputs, replay, evidence parsing, image cleanup, protected-file handling, stale-success reuse, and npm's indirect advisory representation. Existing server/application code, lockfile, coverage thresholds and exclusions were unchanged.

## Actual verification

| Check | Fresh baseline | Final |
| --- | --- | --- |
| Application tests | 219 passed | 219 passed |
| Server tests | 164 passed | 164 passed |
| Python/deployment/Helm tests | 117 passed | 182 passed |
| Server statements / branches / functions / lines | 98.75 / 91.02 / 96.84 / 98.75% | 98.75 / 91.02 / 96.84 / 98.75% |
| Lint, strict TypeScript, browser/server builds | Passed | Passed |
| Strict Pyright for new tooling/tests | — | 0 errors, 0 warnings |
| Guarded Helm schema/lint/render/policy | Passed | Passed in full Python suite |
| Real Gitleaks clean / generated signature cases | — | Exit 0 with 0 findings / exit 1 with 1 finding; no generated value in stdout, stderr or JSON |
| Real required security gate | — | **Blocked**, as detailed below |
| Disposable image verification | — | **Incomplete**; final capacity guard refused with zero Docker calls |
| Hosted positive/negative workflow execution | — | **Not run** |

Commands included `npm ci --ignore-scripts --offline`, `npm test -- --maxWorkers=2`, `npm run test:server:coverage -- --maxWorkers=2`, `npm run lint`, `npm run typecheck`, `npm run build`, `npm run build:server`, `python3 -m unittest discover -s tests`, selected strict Pyright, guarded Helm checks, Bash syntax, whitespace checks and the real security CLI.

Cloud-evicted workspace files required a hydrated temporary source copy. All 201 tracked files recovered from the exact public handoff commit matched Git blobs; all 201 executable modes matched. Current user planning text was recovered and matched its original hashes. The application/configuration copy comprised 70 matching files with a locked dependency install. The Python copy received the verified revision explicitly because it had no `.git` checkout; Helm and the declared YAML parser were supplied explicitly. The existing temporary loopback HTTP test required sandbox elevation. Final application/server checks passed with that boundary available.

All 15 implementation files were atomically returned to the repository and immediately byte/mode verified against tested source. All six pre-existing modified/untracked planning files, including the Word owner-lock file, matched their original bytes. No user work was reset, cleaned, staged or excluded.

## Blocking results and limitations

The final real security CLI exited 1 with the exact reasons `vulnerability-policy-blocked`, `license-review-required`, and `secret-policy-blocked`:

- npm audited all 408 locked production/development/optional/peer packages and reported **2 Critical, 4 High, 11 Moderate**, with zero accepted High exceptions. Critical cannot be waived. The receipt lists affected Critical/High dependency identities and advisory IDs.
- `axe-core@4.13.0` is MPL-2.0 and has no required human review. No approval was inferred from existing use.
- Gitleaks reported **10 generic-api-key signature matches in three existing historical evidence JSON files**. Only locations/rule names were retained. Matched values were withheld, these are not confirmed credential disclosures, and neither historical evidence nor scanner allowlists were changed. Review is still required.

An earlier local image attempt completed the portal image build and was interrupted during the API build when the host exhausted disk space. Cleanup was also interrupted. Subsequent bounded read-only Docker queries timed out, so absence of that run's image/cache state cannot be certified. No shared cache prune, volume deletion or daemon restart was performed. The receipt records the unique validation revision label for a later exact recovery review.

The final helper uses a dedicated digest-pinned cache-only builder with exact cleanup and a 10-GiB admission minimum. Its positive/failure/cleanup paths pass generated tests. The actual host had approximately 3 GiB free; the final helper refused before any Docker call. No further image builds were attempted. Actual local Docker/Buildx versions also differ from the proposed hosted pins; no hosted parity claim is made.

The target guards verify supplied metadata and fake dispatch, not native target collection, artifact-byte authenticity, live Secret protection, installation, persistence survival or rollback compatibility. npm scanning does not cover container OS CVEs or independent supporting Helm artifacts. Repository signature scope covers current text/source/documentation, not Git history or binary documents. Human acceptance remains separate.

## Next execution boundary

Resolve actual policy findings and review requirements without invented exceptions, and restore sufficient capacity/daemon readiness before repeating disposable image verification. Then obtain separate instructions for any concrete branch/commit/push/PR/workflow actions. Any eventual commit includes `dev: jhaynes`.

Actual approved hosted PR/push/manual and negative-gate evidence remains required for WM-27/28 acceptance. WM-29 branch protection remains unselected. This work created no branch, commit, push, PR, hosted dispatch, Jira transition, sprint activation, native validation runtime, credentials, deployment, lab service change, backup/restore, journey/SMTP activation or Cloudflare change.
