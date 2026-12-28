# Web API · B0–B4 · local only

Server only. PR 8's UI fixture is a separate branch. Do not ship its answer
data, fake scores or in-memory login with this server. Mobile session exchange,
publishing, real billing and deployment remain gated.

## Local setup

Use Node 24.22.3 and pnpm 11.25.0. Supply environment variables to the
server process only. Never prefix these values with NEXT_PUBLIC or commit them.

| Key | Local value |
|---|---|
| DATABASE_URL | Disposable PostgreSQL database on 127.0.0.1 named ev_b02_test with ?schema=easy_viet |
| BETTER_AUTH_URL | Web origin without trailing slash, e.g. http://127.0.0.1:3127 |
| BETTER_AUTH_SECRET | Random secret of at least 32 bytes, stable for the lifetime of the sessions |
| GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET | Google web application credentials. Register the origin followed by /api/auth/callback/google as the exact redirect URI. |
| CREEM_TEST_WEBHOOK_SECRET | Generate once with openssl rand -hex 32 and share only between the local server and test process. |
| CREEM_TEST_SIX and CREEM_TEST_UNLIMITED | prod_six and prod_unlimited respectively. These are simulator IDs. |

Real Google approval is external to the automated test. The provider returns
to the configured origin after authentication. A web UI is not mounted here.
Use a fresh local test database for the following checks. Never run this
sequence on the Supabase project. See packages/db/README.md for its baseline.

```sh
pnpm install --frozen-lockfile --ignore-scripts
node packages/db/project-schema.mjs --check
pnpm --filter @easy-viet/db exec prisma generate
pnpm --filter @easy-viet/db exec prisma migrate deploy
pnpm --filter @easy-viet/web typecheck
pnpm --filter @easy-viet/web build
```

For the smoke run, export BETTER_AUTH_URL as http://127.0.0.1:3127, generate
a throwaway secret and set both Google variables to the literal smoke in
both local processes. Start the built server in one terminal and run the
suite in a second terminal with the same environment.

```sh
pnpm --filter @easy-viet/web exec next start --hostname 127.0.0.1 -p 3127
# Second terminal
pnpm --filter @easy-viet/web exec node --test tests/smoke.mjs
```

The suite writes two lessons, test copies, a vocabulary fixture and synthetic accounts in the disposable
database. Discard that database afterwards. Only the test process imports the
Better Auth test helpers. The HTTP checks use signed session cookies and
exercise the built server, Google redirect initiation, token revocation,
denials, two full attempts and transport replay. The browser consent screen
and a successful Google callback require real credentials.

## HTTP contract

For the user routes use same-origin requests with cookies. Mutations require Origin and
application/json. Use compact JSON, exact fields and no duplicate keys.
The caller never supplies user identity, mastery, points or a grant.

| Request | Body or response |
|---|---|
| POST /api/auth/sign-in/social | Send {"provider":"google"} and follow the returned authorization URL. |
| GET /api/auth/callback/google | Provider callback handled by Better Auth. |
| POST /api/auth/sign-out | Empty JSON object. |
| GET /api/v1/profile | id, name, image and learning preferences of the current session. |
| PATCH /api/v1/profile | nativeLang EN/JA/KO/ZH and targetDialect NORTHERN. A stored preference does not indicate translation availability. |
| GET /api/v1/catalog | Published v1.0 nodes of published arcs, version digest and the current learner's summary. |
| POST /api/v1/attempts | nodeId, version and number. Use completed attempts + 1 to start or resume. Reuse a completed number to read its result. |
| POST /api/v1/answers | Same identity plus attemptId, revision, slideId and optionId. Use null only for a step without a question. |
| GET /api/v1/dashboard?month=2026-01&timeZone=Asia%2FHo_Chi_Minh | Calendar days in the requested month, saved nodes, progress, due count and in-app reminders. |
| POST /api/v1/saved | nodeId and saved boolean. Repeating the desired state is safe. |
| GET /api/v1/reviews | due count and next due card, or null. |
| POST /api/v1/reviews | cardId, revision, rating (again or good). Same revision and verdict returns the original due date. |
| GET /api/v1/membership | Effective plan, validity, purchased arcs, usage, cycle end and remaining limited opens. |
| POST /api/v1/membership | plan SIX or UNLIMITED with arcId null, or ARC with a published arcId. Creates or returns a pending test reference. |

After submission read the same attempt again for the next step or result.
A wrong choice advances revision only. Retrying the same delivery returns
the stored verdict. A new answer uses the returned revision. An expired or
revoked session produces 401. Denied origin, missing parent mastery or PRO
produces 403. Unpublished content produces 404. A conflict or changed version
produces 409. Refresh the canonical state before any new action. No automatic
mutation retry. A version change during a run requires reconciliation before
the learner can continue. Live release switching is outside this batch.

The API expects an approved, immutable publication. Tests alone project
a Vietnamese text/choice subset into ev.web.v1. Publication of authoring
drafts, audio, full localization and interactive scene rendering are separate.

## Local Creem simulation

Only the signed simulator uses POST /api/creem/webhook. The handler reads
up to 8192 bytes and verifies creem-signature against the original bytes
using HMAC-SHA256 before parsing. Fixtures use compact JSON and mode local.
See tests/billing.mjs for the exact fixture subset. The simulator requires
a loopback origin, a loopback ev_b02_test database and a test-only secret.
Never connect a payment provider to this route.

A verified subscription.paid or paid arc checkout.completed can grant access.
subscription.canceled, subscription.past_due and subscription.expired disable
that subscription. A full refund.created revokes its matching transaction.
Duplicates return DUPLICATE. Older events return STALE. Ambiguous ownership,
overlap and unmatched reversals return RECONCILE. An event ID with a changed
digest returns 409 after recording the conflicting digest. The private event
log stores identifiers and digests, never payloads or credentials. Inspect
the original fixture when reconciling. No automatic reassignment or replay.

## Delivery checklist · 2026-12-29

- [x] B3 bookmarks, progress, calendar with IANA time zones and derived reminders.
- [x] B3 card creation on completed nodes, due queue and serialized FSRS reviews.
- [x] B4 simulated checkout, signature verification, receipt deduplication, ownership, entitlement, quota and arc bypass.
- [x] B4 verification of mastery and current access on both open and submission.
- [x] The dashboard derives xpTotal, streakDays, studyMinutes, monthXp,
  monthStudyMinutes and daily xp/studyMinutes per spec 10. Minutes are
  estimated from accepted events up to 120 seconds apart. Time in the
  background cannot be distinguished within a short interval.
- [ ] Production vocabulary, IPA and audio publication. The publish-ready check rejects all 4,535 entries. Tests use isolated data.
- [ ] Live checkout, provider validation, operational reconciliation and native billing. No real payments or provider requests.
- [ ] Hosted migrations, production OAuth callback, UI integration and native device tests. Only the local web API is covered here.
