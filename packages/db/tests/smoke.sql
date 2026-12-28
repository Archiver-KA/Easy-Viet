-- Empty, disposable local database only. Real FK/trigger checks, no fixture commits.
BEGIN;
SET LOCAL search_path = pg_catalog, easy_viet, pg_temp;
SET LOCAL plpgsql.check_asserts = on;

DO $access$
DECLARE
  t record;
  row_count_seen bigint;
  tables text[];
BEGIN
  SELECT array_agg(relname::text ORDER BY relname::text COLLATE "C") INTO tables
  FROM pg_class WHERE relnamespace = 'easy_viet'::regnamespace AND relkind IN ('r','p')
    AND relname <> '_prisma_migrations';
  ASSERT tables IS NOT DISTINCT FROM ARRAY['Account', 'BillingContract', 'BillingEvent', 'BillingOwner', 'CardReview', 'EffectiveAccess', 'LearningAttempt', 'LearningSubmission', 'LessonSlide', 'MapNode', 'SavedNode', 'Session', 'StoryArc', 'User', 'UserNodeProgress', 'UserVocabCard', 'Verification', 'VocabItem'], 'Unexpected table set';
  ASSERT NOT EXISTS (SELECT FROM pg_policies WHERE schemaname = 'easy_viet');
  ASSERT NOT EXISTS (SELECT FROM pg_proc WHERE pronamespace = 'easy_viet'::regnamespace
                     AND (prosecdef OR EXISTS (SELECT FROM aclexplode(coalesce(proacl, acldefault('f', proowner)))
                                              WHERE grantee <> proowner))), 'Callable function exposed';
  ASSERT NOT EXISTS (SELECT FROM pg_namespace n, aclexplode(coalesce(n.nspacl, acldefault('n', n.nspowner))) a
                     WHERE n.nspname = 'easy_viet' AND a.grantee <> n.nspowner), 'Schema access exposed';
  FOR t IN SELECT * FROM pg_class WHERE relnamespace = 'easy_viet'::regnamespace
           AND relname::text = ANY(tables)
  LOOP
    ASSERT t.relrowsecurity, 'Missing RLS';
    ASSERT NOT EXISTS (SELECT FROM aclexplode(coalesce(t.relacl, acldefault('r', t.relowner)))
                       WHERE grantee <> t.relowner), 'Non-owner grant';
    EXECUTE format('SELECT 1 FROM easy_viet.%I LIMIT 1', t.relname);
    GET DIAGNOSTICS row_count_seen = ROW_COUNT;
    ASSERT row_count_seen = 0, 'Expected an empty database';
  END LOOP;
END
$access$;

INSERT INTO "User" (id,email,"updatedAt") VALUES
  ('u1','one@example.invalid',now()), ('u2','two@example.invalid',now());
INSERT INTO "Account" (id,"userId","accountId","providerId","updatedAt")
  VALUES ('a1','u1','subject','google',now());
INSERT INTO "Session" (id,"userId",token,"expiresAt","updatedAt")
  VALUES ('s1','u1','fixture',now(),now());
INSERT INTO "StoryArc" (id,slug,"titleJson","descriptionJson") VALUES ('arc','arc','{}','{}');
INSERT INTO "MapNode" (id,"arcId",layer,"titleVi","titleLocalized","sceneAssetId","hotspotsJson")
  VALUES ('n','arc',1,'Xin chào','{}','scene','[]');
INSERT INTO "LessonSlide" (id,"nodeId","orderIndex","slideType","contentJson","maxPoints")
  VALUES ('l1','n',0,'IntroSceneSlide','{}',20), ('l2','n',1,'SentenceBuilderSlide','{}',60);
INSERT INTO "VocabItem" (id,"wordVi",ipa,"tonePattern","cefrLevel","meaningJson","audioUrl","introducedInNodeId")
  VALUES ('v','chào','fixture','fixture','A1','{}','https://example.invalid/','n');
INSERT INTO "UserVocabCard" (id,"userId","vocabId") VALUES ('c','u1','v');
INSERT INTO "UserNodeProgress" (id,"userId","nodeId","isPassed","bestScorePct")
  VALUES ('p1','u1','n',true,100), ('p2','u2','n',false,0);

SET CONSTRAINTS ALL IMMEDIATE;
DO $relations$
BEGIN
  ASSERT (SELECT bool_and("nativeLang" = 'EN' AND "targetDialect" = 'NORTHERN'
                        AND NOT "emailVerified" AND "xpTotal" = 0) FROM "User");
  ASSERT (SELECT NOT "isPublished" AND "passThresholdPct" = 75 AND "accessTier" = 'FREE' FROM "MapNode");
  ASSERT (SELECT bool_and(NOT "isPassed" AND "bestScorePct" = 0 AND attempts = 0) FROM "UserNodeProgress");
  BEGIN
    UPDATE "User" SET email = 'one@example.invalid' WHERE id = 'u2';
    RAISE EXCEPTION 'Duplicate email accepted';
  EXCEPTION WHEN unique_violation THEN NULL; END;
  BEGIN
    INSERT INTO "Account" (id,"userId","accountId","providerId","updatedAt")
      VALUES ('a2','u2','subject','google',now());
    RAISE EXCEPTION 'Duplicate provider/account accepted';
  EXCEPTION WHEN unique_violation THEN NULL; END;
  BEGIN
    INSERT INTO "Session" (id,"userId",token,"expiresAt","updatedAt") VALUES ('s2','u2','fixture',now(),now());
    RAISE EXCEPTION 'Duplicate token accepted';
  EXCEPTION WHEN unique_violation THEN NULL; END;
  BEGIN
    INSERT INTO "UserNodeProgress" (id,"userId","nodeId") VALUES ('p3','u1','n');
    RAISE EXCEPTION 'Duplicate progress accepted';
  EXCEPTION WHEN unique_violation THEN NULL; END;
  BEGIN
    INSERT INTO "UserVocabCard" (id,"userId","vocabId") VALUES ('cv','u1','v');
    RAISE EXCEPTION 'Duplicate card accepted';
  EXCEPTION WHEN unique_violation THEN NULL; END;
  BEGIN
    UPDATE "UserVocabCard" SET "fsrsState" = 4;
    RAISE EXCEPTION 'Invalid FSRS state accepted';
  EXCEPTION WHEN check_violation THEN NULL; END;
  BEGIN
    UPDATE "LessonSlide" SET "orderIndex" = 0 WHERE id = 'l2';
    RAISE EXCEPTION 'Duplicate slide order accepted';
  EXCEPTION WHEN unique_violation THEN NULL; END;
  BEGIN
    UPDATE "MapNode" SET "parentId" = 'missing';
    RAISE EXCEPTION 'Orphan accepted';
  EXCEPTION WHEN foreign_key_violation THEN NULL; END;
  BEGIN
    DELETE FROM "LessonSlide" WHERE id = 'l1';
    RAISE EXCEPTION 'Broken slide total accepted';
  EXCEPTION WHEN check_violation THEN NULL; END;
END
$relations$;

DO $mastery$
DECLARE
  invalid int;
BEGIN
  FOREACH invalid IN ARRAY ARRAY[69,81] LOOP
    BEGIN
      UPDATE "MapNode" SET "passThresholdPct" = invalid;
      RAISE EXCEPTION 'Invalid threshold accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
  END LOOP;
  FOREACH invalid IN ARRAY ARRAY[-1,81] LOOP
    BEGIN
      UPDATE "UserNodeProgress" SET "bestScore" = invalid;
      RAISE EXCEPTION 'Invalid score accepted';
    EXCEPTION WHEN check_violation THEN NULL; END;
  END LOOP;
  BEGIN
    UPDATE "UserNodeProgress" SET "bestScore" = 70;
    RAISE EXCEPTION 'Score accepted without any attempt';
  EXCEPTION WHEN check_violation THEN NULL; END;
  UPDATE "MapNode" SET "passThresholdPct" = 74;
  UPDATE "UserNodeProgress" SET "bestScore" = 59, attempts = 1, "isPassed" = true WHERE id = 'p1';
  ASSERT (SELECT "bestScorePct" = 73 AND NOT "isPassed" AND "completedAt" IS NULL
          FROM "UserNodeProgress" WHERE id = 'p1'), '59/80 must not pass 74%';
  UPDATE "UserNodeProgress" SET "bestScore" = 60, attempts = 2 WHERE id = 'p1';
  UPDATE "UserNodeProgress" SET "bestScore" = 80, attempts = 1 WHERE id = 'p2';
  UPDATE "MapNode" SET "passThresholdPct" = 75;
  ASSERT (SELECT bool_and("isPassed" AND "completedAt" IS NOT NULL) FROM "UserNodeProgress");
  UPDATE "MapNode" SET "passThresholdPct" = 80;
  ASSERT (SELECT NOT "isPassed" FROM "UserNodeProgress" WHERE id = 'p1');
  ASSERT (SELECT "isPassed" FROM "UserNodeProgress" WHERE id = 'p2');
  UPDATE "UserNodeProgress" SET "isPassed" = true, "bestScorePct" = 100 WHERE id = 'p1';
  ASSERT (SELECT NOT "isPassed" AND "bestScorePct" = 75 FROM "UserNodeProgress" WHERE id = 'p1');
  UPDATE "MapNode" SET "passThresholdPct" = 70;
  ASSERT (SELECT bool_and("isPassed") FROM "UserNodeProgress");
  BEGIN
    UPDATE "UserNodeProgress" SET "bestScore" = 0;
    RAISE EXCEPTION 'Best score regressed';
  EXCEPTION WHEN check_violation THEN NULL; END;
END
$mastery$;

SET CONSTRAINTS ALL DEFERRED;
UPDATE "MapNode" SET "maxScore" = 100;
UPDATE "LessonSlide" SET "maxPoints" = 80 WHERE id = 'l2';
SET CONSTRAINTS ALL IMMEDIATE;
DO $cleanup$
BEGIN
  ASSERT (SELECT "bestScorePct" = 60 AND NOT "isPassed" FROM "UserNodeProgress" WHERE id = 'p1');
  DELETE FROM "User" WHERE id = 'u1';
  ASSERT NOT EXISTS (SELECT FROM "Account");
  ASSERT NOT EXISTS (SELECT FROM "Session");
  ASSERT NOT EXISTS (SELECT FROM "UserVocabCard");
  ASSERT (SELECT count(*) = 1 AND min("userId") = 'u2' FROM "UserNodeProgress");
  DELETE FROM "MapNode" WHERE id = 'n';
  ASSERT NOT EXISTS (SELECT FROM "LessonSlide");
  ASSERT NOT EXISTS (SELECT FROM "UserNodeProgress");
  ASSERT (SELECT "introducedInNodeId" IS NULL FROM "VocabItem");
END
$cleanup$;
ROLLBACK;
