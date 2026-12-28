BEGIN;
SET LOCAL search_path = pg_catalog, pg_temp;
-- AlterTable
ALTER TABLE "easy_viet"."LearningSubmission" ADD COLUMN     "submittedAt" TIMESTAMP(3);
-- Leave historical rows undated instead of inventing activity at migration time.
ALTER TABLE easy_viet."LearningSubmission" ALTER COLUMN "submittedAt" SET DEFAULT CURRENT_TIMESTAMP;

-- AlterTable
ALTER TABLE "easy_viet"."UserVocabCard" ADD COLUMN     "lastReviewAt" TIMESTAMP(3),
ADD COLUMN     "learningSteps" INTEGER NOT NULL DEFAULT 0;

-- CreateTable
CREATE TABLE "easy_viet"."SavedNode" (
    "userId" TEXT NOT NULL,
    "nodeId" TEXT NOT NULL,

    CONSTRAINT "SavedNode_pkey" PRIMARY KEY ("userId","nodeId")
);

-- CreateTable
CREATE TABLE "easy_viet"."CardReview" (
    "cardId" TEXT NOT NULL,
    "revision" INTEGER NOT NULL,
    "rating" TEXT NOT NULL,
    "reviewedAt" TIMESTAMP(3) NOT NULL,
    "dueAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "CardReview_pkey" PRIMARY KEY ("cardId","revision")
);

-- CreateTable
CREATE TABLE "easy_viet"."BillingOwner" (
    "provider" TEXT NOT NULL,
    "customerId" TEXT NOT NULL,
    "userId" TEXT NOT NULL,

    CONSTRAINT "BillingOwner_pkey" PRIMARY KEY ("provider","customerId")
);

-- CreateTable
CREATE TABLE "easy_viet"."BillingContract" (
    "id" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "provider" TEXT NOT NULL,
    "productId" TEXT NOT NULL,
    "plan" TEXT NOT NULL,
    "arcId" TEXT,
    "externalId" TEXT,
    "customerId" TEXT,
    "transactionId" TEXT,
    "state" TEXT NOT NULL DEFAULT 'PENDING',
    "startsAt" TIMESTAMP(3),
    "endsAt" TIMESTAMP(3),
    "providerTime" TIMESTAMP(3),

    CONSTRAINT "BillingContract_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "easy_viet"."EffectiveAccess" (
    "userId" TEXT NOT NULL,
    "selectedId" TEXT,
    "cycleStart" TIMESTAMP(3) NOT NULL,
    "cycleEnd" TIMESTAMP(3) NOT NULL,
    "used" INTEGER NOT NULL DEFAULT 0,

    CONSTRAINT "EffectiveAccess_pkey" PRIMARY KEY ("userId")
);

-- CreateTable
CREATE TABLE "easy_viet"."BillingEvent" (
    "provider" TEXT NOT NULL,
    "eventId" TEXT NOT NULL,
    "eventType" TEXT NOT NULL,
    "digest" TEXT NOT NULL,
    "conflictingDigests" TEXT[] NOT NULL DEFAULT ARRAY[]::TEXT[],
    "outcome" TEXT NOT NULL,
    "transactionId" TEXT,
    "providerTime" TIMESTAMP(3) NOT NULL,
    "receivedAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "BillingEvent_pkey" PRIMARY KEY ("provider","eventId")
);

-- CreateIndex
CREATE INDEX "SavedNode_nodeId_idx" ON "easy_viet"."SavedNode"("nodeId");

-- CreateIndex
CREATE INDEX "BillingOwner_userId_idx" ON "easy_viet"."BillingOwner"("userId");

-- CreateIndex
CREATE INDEX "BillingContract_arcId_idx" ON "easy_viet"."BillingContract"("arcId");

-- CreateIndex
CREATE UNIQUE INDEX "BillingContract_provider_externalId_key" ON "easy_viet"."BillingContract"("provider", "externalId");

-- CreateIndex
CREATE UNIQUE INDEX "BillingContract_provider_transactionId_key" ON "easy_viet"."BillingContract"("provider", "transactionId");

-- CreateIndex
CREATE UNIQUE INDEX "BillingContract_userId_id_key" ON "easy_viet"."BillingContract"("userId", "id");

-- CreateIndex
CREATE INDEX "BillingEvent_provider_transactionId_idx" ON "easy_viet"."BillingEvent"("provider", "transactionId");

-- CreateIndex
CREATE INDEX "UserVocabCard_userId_dueDate_idx" ON "easy_viet"."UserVocabCard"("userId", "dueDate");

-- AddForeignKey
ALTER TABLE "easy_viet"."SavedNode" ADD CONSTRAINT "SavedNode_userId_fkey" FOREIGN KEY ("userId") REFERENCES "easy_viet"."User"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "easy_viet"."SavedNode" ADD CONSTRAINT "SavedNode_nodeId_fkey" FOREIGN KEY ("nodeId") REFERENCES "easy_viet"."MapNode"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "easy_viet"."CardReview" ADD CONSTRAINT "CardReview_cardId_fkey" FOREIGN KEY ("cardId") REFERENCES "easy_viet"."UserVocabCard"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "easy_viet"."BillingOwner" ADD CONSTRAINT "BillingOwner_userId_fkey" FOREIGN KEY ("userId") REFERENCES "easy_viet"."User"("id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "easy_viet"."BillingContract" ADD CONSTRAINT "BillingContract_userId_fkey" FOREIGN KEY ("userId") REFERENCES "easy_viet"."User"("id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "easy_viet"."BillingContract" ADD CONSTRAINT "BillingContract_arcId_fkey" FOREIGN KEY ("arcId") REFERENCES "easy_viet"."StoryArc"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "easy_viet"."EffectiveAccess" ADD CONSTRAINT "EffectiveAccess_userId_fkey" FOREIGN KEY ("userId") REFERENCES "easy_viet"."User"("id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "easy_viet"."EffectiveAccess" ADD CONSTRAINT "EffectiveAccess_userId_selectedId_fkey" FOREIGN KEY ("userId", "selectedId") REFERENCES "easy_viet"."BillingContract"("userId", "id") ON DELETE RESTRICT ON UPDATE RESTRICT;

ALTER TABLE easy_viet."UserVocabCard" ADD CHECK ("learningSteps" >= 0);
ALTER TABLE easy_viet."CardReview" ADD CHECK (revision >= 0 AND rating IN ('again','good'));
ALTER TABLE easy_viet."EffectiveAccess" ADD CHECK (used BETWEEN 0 AND 6 AND "cycleEnd" > "cycleStart");
ALTER TABLE easy_viet."BillingContract"
  ADD CHECK (plan IN ('SIX','UNLIMITED','ARC') AND (plan='ARC') = ("arcId" IS NOT NULL)),
  ADD CHECK (state IN ('PENDING','ACTIVE','CANCELED','EXPIRED','PAST_DUE','REFUNDED')),
  ADD CHECK (state <> 'ACTIVE' OR ("externalId" IS NOT NULL AND "customerId" IS NOT NULL AND
      "transactionId" IS NOT NULL AND (plan='ARC' OR
      ("startsAt" IS NOT NULL AND "endsAt" IS NOT NULL AND "startsAt" < "endsAt"))));

DO $private$
DECLARE name text; client text;
BEGIN
  FOREACH name IN ARRAY ARRAY['BillingContract','BillingOwner','BillingEvent','EffectiveAccess','CardReview','SavedNode']
  LOOP
    EXECUTE format('ALTER TABLE easy_viet.%I ENABLE ROW LEVEL SECURITY',name);
    EXECUTE format('REVOKE ALL ON easy_viet.%I FROM PUBLIC',name);
    FOR client IN SELECT rolname FROM pg_roles WHERE rolname IN ('anon','authenticated','service_role')
    LOOP
      EXECUTE format('REVOKE ALL ON easy_viet.%I FROM %I',name,client);
    END LOOP;
  END LOOP;
END
$private$;
COMMIT;
