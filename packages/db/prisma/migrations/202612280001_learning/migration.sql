-- Local PostgreSQL foundation, spec 02 sections 1–3 only.
BEGIN;
SET LOCAL search_path = pg_catalog, pg_temp;

-- Prisma can create the target schema and its history table before this step.
CREATE SCHEMA IF NOT EXISTS easy_viet;
DO $guard$
BEGIN
  IF NOT EXISTS (
    SELECT FROM pg_namespace
    WHERE nspname = 'easy_viet' AND nspowner = current_user::regrole
  ) OR EXISTS (
    SELECT FROM pg_class WHERE relnamespace = 'easy_viet'::regnamespace
      AND relkind IN ('r', 'p', 'v', 'm', 'f') AND relname <> '_prisma_migrations'
  ) THEN
    RAISE EXCEPTION 'Expected an empty, locally owned easy_viet schema';
  END IF;
END
$guard$;
REVOKE ALL ON SCHEMA easy_viet FROM PUBLIC;

-- CreateEnum
CREATE TYPE "easy_viet"."SourceLang" AS ENUM ('JA', 'KO', 'EN', 'ZH');

-- CreateEnum
CREATE TYPE "easy_viet"."Dialect" AS ENUM ('NORTHERN', 'SOUTHERN');

-- CreateEnum
CREATE TYPE "easy_viet"."CefrLevel" AS ENUM ('PRE_A1', 'A1', 'A2', 'B1', 'B2', 'C1', 'C2');

-- CreateEnum
CREATE TYPE "easy_viet"."AccessTier" AS ENUM ('FREE', 'PRO');

-- CreateEnum
CREATE TYPE "easy_viet"."SlideType" AS ENUM ('IntroSceneSlide', 'ToneVisualizerSlide', 'PronounMapSlide', 'SentenceBuilderSlide', 'SummaryScoreSlide');

-- CreateTable
CREATE TABLE "easy_viet"."User" (
    "id" TEXT NOT NULL,
    "email" TEXT NOT NULL,
    "name" TEXT,
    "image" TEXT,
    "emailVerified" BOOLEAN NOT NULL DEFAULT false,
    "nativeLang" "easy_viet"."SourceLang" NOT NULL DEFAULT 'EN',
    "targetDialect" "easy_viet"."Dialect" NOT NULL DEFAULT 'NORTHERN',
    "xpTotal" INTEGER NOT NULL DEFAULT 0,
    "streakDays" INTEGER NOT NULL DEFAULT 0,
    "lastActiveAt" TIMESTAMP(3),
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "User_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "easy_viet"."Account" (
    "id" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "accountId" TEXT NOT NULL,
    "providerId" TEXT NOT NULL,
    "accessToken" TEXT,
    "refreshToken" TEXT,
    "expiresAt" TIMESTAMP(3),
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "Account_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "easy_viet"."Session" (
    "id" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "token" TEXT NOT NULL,
    "expiresAt" TIMESTAMP(3) NOT NULL,
    "ipAddress" TEXT,
    "userAgent" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "Session_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "easy_viet"."StoryArc" (
    "id" TEXT NOT NULL,
    "slug" TEXT NOT NULL,
    "titleJson" JSONB NOT NULL,
    "descriptionJson" JSONB NOT NULL,
    "creemProductId" TEXT,
    "isPublished" BOOLEAN NOT NULL DEFAULT false,
    "sortOrder" INTEGER NOT NULL DEFAULT 0,

    CONSTRAINT "StoryArc_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "easy_viet"."MapNode" (
    "id" TEXT NOT NULL,
    "arcId" TEXT NOT NULL,
    "parentId" TEXT,
    "layer" INTEGER NOT NULL,
    "cefrLevel" "easy_viet"."CefrLevel" NOT NULL DEFAULT 'A1',
    "accessTier" "easy_viet"."AccessTier" NOT NULL DEFAULT 'FREE',
    "passThresholdPct" INTEGER NOT NULL DEFAULT 75,
    "titleVi" TEXT NOT NULL,
    "titleLocalized" JSONB NOT NULL,
    "mapCoordsJson" JSONB,
    "sceneAssetId" TEXT NOT NULL,
    "hotspotsJson" JSONB NOT NULL,
    "maxScore" INTEGER NOT NULL DEFAULT 80,
    "isPublished" BOOLEAN NOT NULL DEFAULT false,
    "releasePhase" TEXT,

    CONSTRAINT "MapNode_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "easy_viet"."LessonSlide" (
    "id" TEXT NOT NULL,
    "nodeId" TEXT NOT NULL,
    "orderIndex" INTEGER NOT NULL,
    "slideType" "easy_viet"."SlideType" NOT NULL,
    "contentJson" JSONB NOT NULL,
    "maxPoints" INTEGER NOT NULL DEFAULT 20,

    CONSTRAINT "LessonSlide_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "easy_viet"."UserNodeProgress" (
    "id" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "nodeId" TEXT NOT NULL,
    "bestScore" INTEGER NOT NULL DEFAULT 0,
    "bestScorePct" INTEGER NOT NULL DEFAULT 0,
    "isPassed" BOOLEAN NOT NULL DEFAULT false,
    "attempts" INTEGER NOT NULL DEFAULT 0,
    "unlockedAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "completedAt" TIMESTAMP(3),

    CONSTRAINT "UserNodeProgress_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "easy_viet"."VocabItem" (
    "id" TEXT NOT NULL,
    "wordVi" TEXT NOT NULL,
    "ipa" TEXT NOT NULL,
    "tonePattern" TEXT NOT NULL,
    "cefrLevel" "easy_viet"."CefrLevel" NOT NULL,
    "meaningJson" JSONB NOT NULL,
    "audioUrl" TEXT NOT NULL,
    "assetId" TEXT,
    "introducedInNodeId" TEXT,

    CONSTRAINT "VocabItem_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "easy_viet"."UserVocabCard" (
    "id" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "vocabId" TEXT NOT NULL,
    "stability" DOUBLE PRECISION NOT NULL DEFAULT 0,
    "difficulty" DOUBLE PRECISION NOT NULL DEFAULT 0,
    "elapsedDays" INTEGER NOT NULL DEFAULT 0,
    "scheduledDays" INTEGER NOT NULL DEFAULT 0,
    "reps" INTEGER NOT NULL DEFAULT 0,
    "lapses" INTEGER NOT NULL DEFAULT 0,
    "fsrsState" INTEGER NOT NULL DEFAULT 0,
    "dueDate" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "UserVocabCard_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "User_email_key" ON "easy_viet"."User"("email");

-- CreateIndex
CREATE UNIQUE INDEX "Account_providerId_accountId_key" ON "easy_viet"."Account"("providerId", "accountId");

-- CreateIndex
CREATE UNIQUE INDEX "Session_token_key" ON "easy_viet"."Session"("token");

-- CreateIndex
CREATE UNIQUE INDEX "StoryArc_slug_key" ON "easy_viet"."StoryArc"("slug");

-- CreateIndex
CREATE UNIQUE INDEX "LessonSlide_nodeId_orderIndex_key" ON "easy_viet"."LessonSlide"("nodeId", "orderIndex");

-- CreateIndex
CREATE UNIQUE INDEX "UserNodeProgress_userId_nodeId_key" ON "easy_viet"."UserNodeProgress"("userId", "nodeId");

-- CreateIndex
CREATE UNIQUE INDEX "UserVocabCard_userId_vocabId_key" ON "easy_viet"."UserVocabCard"("userId", "vocabId");

-- AddForeignKey
ALTER TABLE "easy_viet"."Account" ADD CONSTRAINT "Account_userId_fkey" FOREIGN KEY ("userId") REFERENCES "easy_viet"."User"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "easy_viet"."Session" ADD CONSTRAINT "Session_userId_fkey" FOREIGN KEY ("userId") REFERENCES "easy_viet"."User"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "easy_viet"."MapNode" ADD CONSTRAINT "MapNode_arcId_fkey" FOREIGN KEY ("arcId") REFERENCES "easy_viet"."StoryArc"("id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "easy_viet"."MapNode" ADD CONSTRAINT "MapNode_parentId_fkey" FOREIGN KEY ("parentId") REFERENCES "easy_viet"."MapNode"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "easy_viet"."LessonSlide" ADD CONSTRAINT "LessonSlide_nodeId_fkey" FOREIGN KEY ("nodeId") REFERENCES "easy_viet"."MapNode"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "easy_viet"."UserNodeProgress" ADD CONSTRAINT "UserNodeProgress_userId_fkey" FOREIGN KEY ("userId") REFERENCES "easy_viet"."User"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "easy_viet"."UserNodeProgress" ADD CONSTRAINT "UserNodeProgress_nodeId_fkey" FOREIGN KEY ("nodeId") REFERENCES "easy_viet"."MapNode"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "easy_viet"."VocabItem" ADD CONSTRAINT "VocabItem_introducedInNodeId_fkey" FOREIGN KEY ("introducedInNodeId") REFERENCES "easy_viet"."MapNode"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "easy_viet"."UserVocabCard" ADD CONSTRAINT "UserVocabCard_userId_fkey" FOREIGN KEY ("userId") REFERENCES "easy_viet"."User"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "easy_viet"."UserVocabCard" ADD CONSTRAINT "UserVocabCard_vocabId_fkey" FOREIGN KEY ("vocabId") REFERENCES "easy_viet"."VocabItem"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- SQL-only checks supplement the Prisma model.
ALTER TABLE easy_viet."MapNode"
  ADD CONSTRAINT threshold_range CHECK ("passThresholdPct" BETWEEN 70 AND 80),
  ADD CONSTRAINT positive_max_score CHECK ("maxScore" > 0);
ALTER TABLE easy_viet."LessonSlide"
  ADD CONSTRAINT nonnegative_points CHECK ("maxPoints" >= 0);
ALTER TABLE easy_viet."UserNodeProgress"
  ADD CONSTRAINT score_range CHECK ("bestScorePct" BETWEEN 0 AND 100),
  ADD CONSTRAINT nonnegative_attempts CHECK (attempts >= 0),
  ADD CONSTRAINT new_progress CHECK (attempts > 0 OR "bestScore" = 0);
ALTER TABLE easy_viet."UserVocabCard"
  ADD CONSTRAINT fsrs_state_range CHECK ("fsrsState" BETWEEN 0 AND 3);

-- MG-03. Check the final graph, including both sides of a moved slide.
CREATE FUNCTION easy_viet.check_slide_total() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path = pg_catalog, pg_temp AS $$
DECLARE
  ids text[];
  node record;
BEGIN
  IF TG_TABLE_NAME = 'MapNode' THEN
    ids := ARRAY[NEW.id];
  ELSE
    ids := ARRAY[OLD."nodeId", NEW."nodeId"];
  END IF;
  FOR node IN SELECT id, "maxScore" FROM easy_viet."MapNode"
              WHERE id = ANY(ids) ORDER BY id FOR NO KEY UPDATE
  LOOP
    IF node."maxScore" <> (SELECT coalesce(sum("maxPoints"), 0)
                            FROM easy_viet."LessonSlide" WHERE "nodeId" = node.id) THEN
      RAISE EXCEPTION 'Node score must equal the sum of its slide points' USING ERRCODE = '23514';
    END IF;
  END LOOP;
  RETURN NULL;
END
$$;

CREATE CONSTRAINT TRIGGER node_total
AFTER INSERT OR UPDATE OF "maxScore" ON easy_viet."MapNode"
DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION easy_viet.check_slide_total();
CREATE CONSTRAINT TRIGGER slide_total
AFTER INSERT OR DELETE OR UPDATE OF "nodeId", "maxPoints" ON easy_viet."LessonSlide"
DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION easy_viet.check_slide_total();

-- MG-03/04. Only the stored best raw score and the node determine the snapshot.
CREATE FUNCTION easy_viet.derive_mastery() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path = pg_catalog, pg_temp AS $$
DECLARE
  maximum integer;
  threshold integer;
BEGIN
  IF TG_OP = 'INSERT' OR OLD."nodeId" IS DISTINCT FROM NEW."nodeId" THEN
    -- A share lock alone lets a REPEATABLE READ threshold change miss a
    -- concurrent insert. Version the same parent row so stale writers abort.
    -- The node_mastery WHEN clause skips this value-preserving update.
    UPDATE easy_viet."MapNode" SET "passThresholdPct" = "passThresholdPct"
      WHERE id = NEW."nodeId" RETURNING "maxScore", "passThresholdPct" INTO maximum, threshold;
  ELSE
    SELECT "maxScore", "passThresholdPct" INTO maximum, threshold
      FROM easy_viet."MapNode" WHERE id = NEW."nodeId" FOR SHARE;
  END IF;
  IF NOT FOUND THEN
    RAISE EXCEPTION 'Unknown progress node' USING ERRCODE = '23503';
  END IF;
  IF NEW."bestScore" NOT BETWEEN 0 AND maximum THEN
    RAISE EXCEPTION 'Score out of range' USING ERRCODE = '23514';
  END IF;
  IF TG_OP = 'UPDATE' AND (NEW."bestScore" < OLD."bestScore" OR NEW.attempts < OLD.attempts) THEN
    RAISE EXCEPTION 'Progress cannot decrease' USING ERRCODE = '23514';
  END IF;
  NEW."bestScorePct" := (NEW."bestScore"::bigint * 100) / maximum;
  NEW."isPassed" := NEW."bestScorePct" >= threshold;
  NEW."completedAt" := OLD."completedAt";
  IF NEW."isPassed" AND (TG_OP = 'INSERT' OR NOT OLD."isPassed") THEN
    NEW."completedAt" := CURRENT_TIMESTAMP;
  END IF;
  RETURN NEW;
END
$$;

CREATE TRIGGER progress_snapshot
BEFORE INSERT OR UPDATE ON easy_viet."UserNodeProgress"
FOR EACH ROW EXECUTE FUNCTION easy_viet.derive_mastery();

CREATE FUNCTION easy_viet.refresh_mastery() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path = pg_catalog, pg_temp AS $$
BEGIN
  -- Re-run the same BEFORE trigger for every affected user.
  UPDATE easy_viet."UserNodeProgress" SET "isPassed" = "isPassed" WHERE "nodeId" = NEW.id;
  RETURN NULL;
END
$$;

CREATE TRIGGER node_mastery
AFTER UPDATE OF "passThresholdPct", "maxScore" ON easy_viet."MapNode"
FOR EACH ROW WHEN (OLD."passThresholdPct" <> NEW."passThresholdPct" OR OLD."maxScore" <> NEW."maxScore")
EXECUTE FUNCTION easy_viet.refresh_mastery();

-- Private schema. No new roles, grants, client policies or definer functions.
ALTER TABLE easy_viet."User" ENABLE ROW LEVEL SECURITY;
ALTER TABLE easy_viet."Account" ENABLE ROW LEVEL SECURITY;
ALTER TABLE easy_viet."Session" ENABLE ROW LEVEL SECURITY;
ALTER TABLE easy_viet."StoryArc" ENABLE ROW LEVEL SECURITY;
ALTER TABLE easy_viet."MapNode" ENABLE ROW LEVEL SECURITY;
ALTER TABLE easy_viet."LessonSlide" ENABLE ROW LEVEL SECURITY;
ALTER TABLE easy_viet."UserNodeProgress" ENABLE ROW LEVEL SECURITY;
ALTER TABLE easy_viet."VocabItem" ENABLE ROW LEVEL SECURITY;
ALTER TABLE easy_viet."UserVocabCard" ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON ALL TABLES IN SCHEMA easy_viet FROM PUBLIC;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA easy_viet FROM PUBLIC;
DO $private$
DECLARE
  client_role text;
BEGIN
  FOR client_role IN SELECT rolname FROM pg_roles
                     WHERE rolname IN ('anon', 'authenticated', 'service_role')
  LOOP
    EXECUTE format('REVOKE ALL ON SCHEMA easy_viet FROM %I', client_role);
    EXECUTE format('REVOKE ALL ON ALL TABLES IN SCHEMA easy_viet FROM %I', client_role);
    EXECUTE format('REVOKE ALL ON ALL FUNCTIONS IN SCHEMA easy_viet FROM %I', client_role);
  END LOOP;
END
$private$;
COMMIT;
