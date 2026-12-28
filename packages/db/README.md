# Easy Viet • private PostgreSQL

[Spec 02](../../docs/specs/02_database_schema.txt) owns the models. The checked-in
Prisma schema projects 18 private models and excludes legacy billing. The B1/B2 migration adds three private models
for OAuth verification, attempts and submissions. The adapter expects an
Account.password field. A database check enforces NULL for Google-only login.
The B3/B4 migration adds SavedNode, CardReview, BillingOwner,
BillingContract, EffectiveAccess and BillingEvent. Old submissions remain
undated. No synthetic history or vocabulary is imported.
Follow apps/web/README.md to reproduce the server integration.

## Easy-Viet on Supabase

The Singapore project has three entries in Supabase migration history.

| Prisma source directory | Hosted migration |
| --- | --- |
| 202612280001_learning | 20261228143049_easy_viet_learning |
| 202612290001_web_learning | 20261228234132_easy_viet_web_learning |
| 202612290002_review_billing | 20261228234141_easy_viet_review_billing |

Keep these SQL files immutable. The initial SQL came from
`21a58973c163ddbebfb75ce1754618799202bd77`. B6 applied the two deltas
from `e5d3ec6e405a9184edad4ee80165bd09d911c1ca` within hosted transactions.
There is no hosted Prisma migration history table. Do not run migrate deploy
there. Before changing migration tools, verify the schema and baseline all
three as applied without replaying their DDL.

The B6 access checks found 18 empty tables with RLS enabled, zero client
policies, no grants to client roles and 20 foreign keys. No fixtures or
credentials were written. Advisor findings about RLS without policies and
index coverage were informational. The web process still needs a suitable
private connection. End-to-end writes were tested on loopback only.

The initial cloud smoke run locked all nine empty tables, ran the SQL test
body in a rollback-only subtransaction, then verified zero rows in each table.
All nine tables had RLS enabled with no client policies. The anon,
authenticated and service_role roles had no schema usage, table privileges or
function execution rights in easy_viet. Four application triggers and ten
foreign keys were present. Supabase reported seven foreign keys without
covering indexes at INFO level. No indexes were added outside this migration.

## Reproduce on a disposable local database

Tested with Node 24.22.3, pnpm 11.25.0, PostgreSQL 17.12 and Prisma CLI
6.19.3 pinned in this package.
Use an empty local database owned by the migration user. Set PGHOST, PGPORT,
PGUSER and PGDATABASE to that database for psql. Set DATABASE_URL for Prisma to
the same local database with schema=easy_viet. Keep credentials out of Git.
From the repository root, with that CLI on PATH, run

```sh
node packages/db/project-schema.mjs --check
schema=packages/db/prisma/schema.prisma
prisma validate --schema "$schema"
prisma migrate deploy --schema "$schema"
prisma migrate diff --from-schema-datasource "$schema" --to-schema-datamodel "$schema" --exit-code
prisma migrate deploy --schema "$schema"
psql -X -v ON_ERROR_STOP=1 -f packages/db/tests/smoke.sql
```

The second deployment must have nothing pending. The SQL test rolls back its
fixtures. Prisma diff covers model structure. SQL assertions separately check
the expected table set, grants, RLS, relationships and state transitions.
After an approved spec change, regenerate with
`node packages/db/project-schema.mjs` and review the SQL diff separately.

## Write contract

- Keep easy_viet outside exposed schemas. Only the local owner accesses data.
  RLS has no client policies. No roles are created. Production access remains
  a separate review. Never ship the owner connection in an app.
- Insert a node and its slides in one transaction. At commit their point total
  must equal the positive maximum. Moving a slide checks both affected nodes.
- [Spec 10](../../docs/specs/10_invariant_and_state_transition.md) defines mastery.
  Only a trusted backend may supply a graded raw score. The database derives
  the integer percentage, pass flag and pass timestamp. These checks do not
  authorize an unlock, validate lesson answers or consume quota.
- Inserting progress versions its parent row, so concurrent first attempts on
  one node can wait. A lock alone allows an older transaction snapshot to miss
  the new row. On serialization failure or deadlock, roll back the whole unit.
  An eventual API must revalidate before any retry or external interaction.

## Two-session regression

Use a separate disposable local database for each interleaving. Apply the
migration. In one transaction run the fixture statements from the first
User insert up to, excluding, the UserNodeProgress insert in tests/smoke.sql.
Commit these temporary fixtures. Set both sessions' search paths to
`pg_catalog, easy_viet, pg_temp`. Start both transactions at the same isolation
level. Execute one statement per session in the order under test.

```sql
-- A
INSERT INTO "UserNodeProgress" (id,"userId","nodeId","bestScore",attempts)
VALUES ('x','u1','n',60,1);

-- B
UPDATE "MapNode" SET "passThresholdPct" = 80 WHERE id = 'n';
```

Wait until pg_blocking_pids identifies the first writer as the blocker of the
second. Commit the first. Commit the second or, on SQLSTATE 40001, roll it back
and replay its statement in a fresh transaction. Repeat in reverse order at
READ COMMITTED, REPEATABLE READ and SERIALIZABLE. Each run must return exactly
one row with (75, 80, false). Discard each local test database after use.

```sql
SELECT p."bestScorePct", n."passThresholdPct", p."isPassed"
FROM easy_viet."UserNodeProgress" p JOIN easy_viet."MapNode" n ON n.id = p."nodeId";
```
