# Gatus no-response compatibility correction

Scope: targeted local correction requested November 25, 2026 after [signed-in browser verification](evidence/wm-sprint1-browser-live-2026-11-25.json). Deployment, incident transitions, role/settings changes, credentials, Jira workflow changes, commits and pushes remain separate.

## Problem and success criteria

Pinned Gatus 5.34.0 omits `status` when its integer HTTP status is zero. A request failure returns before assigning a response status; duration, success and timestamp remain present. The existing adapter required numeric status on every historical result before selecting the newest result. Two valid older failed records therefore made the entire internal collector unavailable and degraded all six services despite newer healthy results.

Criteria defined before the production edit:

- Accept an omitted own `status` field or explicit zero only when `success` is `false`; normalize the absent HTTP response explicitly to `statusCode: null`.
- A newest no-response failure stays failing, with its own timestamp and duration. An older valid failure must not poison a newer healthy result or an unrelated valid endpoint. Preserve newest-by-timestamp and stale handling.
- Required duration, success and timestamp stay required. Reject null, undefined, string/object status, missing status on success, contradictory zero-status success, invalid dates, and nonfinite/fractional/negative numeric evidence. Reject genuinely malformed history rather than discarding it or falling back to an older healthy result.
- Preserve Gatus's configured success decision for reported nonzero statuses, including nonstandard codes; do not assume success means HTTP 2xx. Serialized status is a finite integer in 0–999; duration is a finite nonnegative integer.
- Keep strict types and the existing normalized nullable status contract. Make no frontend/schema, provider configuration, history cleanup or fixture fallback change.
- Pass focused regression tests, the full application/server suites, lint, typecheck and both builds. Maintain at least 90% configured server statements, branches, functions and lines without changing coverage thresholds or exclusions.

Failure cases include older and newest omitted-status failures, explicit zero, out-of-order history, stale results, unrelated valid endpoints, successful custom statuses, present-invalid versus omitted fields, malformed historical records and sensitive-value diagnostics. Tests use generated data and fake HTTP clients only.

## Verified contracts

- [Pinned Gatus result serialization](https://github.com/TwiN/gatus/blob/1c532971cbac4bc243c6a82fd641ab58b1199993/config/endpoint/result.go#L8-L39): `status,omitempty`; duration, success and timestamp are serialized.
- [Pinned Gatus HTTP failure path](https://github.com/TwiN/gatus/blob/1c532971cbac4bc243c6a82fd641ab58b1199993/config/endpoint/endpoint.go#L547-L560): transport failure returns before response status assignment.
- [Go HTTP response parsing](https://go.dev/src/net/http/response.go): three-digit nonnegative status parsing supports preserving serialized custom values rather than imposing a new 2xx or 599 limit.
- The existing shared observation and service detail UI already support `statusCode: null` as “No HTTP status.” No new fallback or invented HTTP code is needed.

## Verification context

Fresh pre-change baseline: 10 focused Gatus tests and 132 server tests passed. Configured server coverage was statements/lines 98.75%, branches 90.89%, functions 96.84%. The new focused red run executed 42 tests: 15 failed, 27 passed, against the unchanged parser.

Checks use a new isolated source copy at `/private/tmp/wm-gatus-fix-verification` with the existing locked dependency tree. Workspace cloud-evicted dependencies and all prior user/Sprint 1 changes are preserved. The existing HTTP integration test uses a temporary loopback server closed in `finally`; no lab services are deployed or changed by these tests.

## Implementation and final verification

The targeted parser change makes its internal status type nullable. It validates required fields first, then accepts an omitted own status property or zero only on failed results. Other reported statuses retain Gatus's success decision. Newest selection, stale handling and rejection of genuinely malformed history remain intact. No shared schema or frontend change was required.

The 42 focused tests passed after the correction and again during independent review. Full verification passed:

| Check | Result |
| --- | --- |
| `npm test -- --maxWorkers=2` | 219 tests passed across 22 files |
| `npm run test:server:coverage -- --maxWorkers=2` | 164 tests passed across 17 files |
| Configured aggregate server coverage | Statements 98.75%, branches 91.02%, functions 96.84%, lines 98.75% |
| Modified Gatus module coverage | 100% statements, branches, functions and lines |
| `npm run lint`, `npm run typecheck` | Passed |
| `npm run build`, `npm run build:server` | Passed; browser output inspected and compiled server behavior exercised |
| Explicit strict typecheck of the Gatus test and imported types | Passed |
| Python/deployment/Helm suite | 117 tests passed in 111.106 seconds in the actual worktree |
| Targeted Git diff whitespace check | Passed |

Coverage thresholds and the pre-existing `main.ts`/`source.ts` exclusions were unchanged. Seventy application/configuration/package files matched the tested temporary copy byte-for-byte. The verification source manifest hash is `988917f3957919e1ece21c259eadeafb407aad737a105fe6f5b9af5068883bdc`.

Compiled-runtime checks independently confirmed: valid older no-response history plus newer success returns healthy; a newest no-response or zero-status failure returns failing with `statusCode: null`; present-null historical status and omitted status on success still reject the collector. No raw live Gatus history or credentials were copied into tests or reports.

See the [sanitized correction evidence](evidence/gatus-no-response-fix-2026-11-25.json) for source identities and results. All prior Sprint 1 and user changes remain preserved; the correction remains uncommitted on `main`.

## Deployment boundary

This is a local source correction. No deployment, restart, Gatus history cleanup, credential change, Cloudflare change or Jira mutation was performed. Live remediation cannot be claimed from local tests or natural recovery when old Gatus history rolls out. Redeployment through the existing Compose procedure and a new live check remain necessary to establish the deployed behavior. The correction preserves actual failed probe results; it does not repair an underlying transport failure.

## Subsequent user redeployment — November 25, 2026

After the user redeployed, live read-only verification confirmed candidate `candidate-b73c79fbcf43e8278c8de6c6b31776f634eae6f37b5acc0cdbfcf9269a74c07d`. The deployed Gatus source matches the tested correction; portal/API tags, immutable image IDs and actual image OCI revision labels match the successful-deployment marker. Both application containers were healthy with zero restarts, all nine project containers were running, and `status`, `verify` and `preflight` passed.

A signed-in internal-browser refresh at 9:32:55 PM Eastern showed all six catalog services healthy, all four sources available/current, and zero reachability conflicts. The sampled Gatus history contained 350 records and no omitted-status failures, so the edge case remains established by regression tests and deployed source identity rather than an induced live failure. No incident, role, settings or infrastructure changes were performed during verification. Full multi-role/mutation acceptance and sustained lab stability remain separate.

See the [live correction verification](evidence/gatus-no-response-live-2026-11-25.json). The preceding deployment-boundary paragraph records the earlier local-only phase; this later observation establishes deployment of the correction without authorizing further live changes.
