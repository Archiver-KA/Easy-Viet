BEGIN;
SET LOCAL search_path = pg_catalog, pg_temp;
-- AlterTable
ALTER TABLE "easy_viet"."Account" ADD COLUMN     "idToken" TEXT,
ADD COLUMN     "refreshTokenExpiresAt" TIMESTAMP(3),
ADD COLUMN     "scope" TEXT,
ADD COLUMN     "password" TEXT,
ADD CONSTRAINT no_password_login CHECK ("password" IS NULL);

-- CreateTable
CREATE TABLE "easy_viet"."Verification" (
    "id" TEXT NOT NULL,
    "identifier" TEXT NOT NULL,
    "value" TEXT NOT NULL,
    "expiresAt" TIMESTAMP(3) NOT NULL,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "Verification_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "easy_viet"."LearningAttempt" (
    "id" TEXT NOT NULL,
    "progressId" TEXT NOT NULL,
    "number" INTEGER NOT NULL,
    "version" TEXT NOT NULL,
    "cursor" INTEGER NOT NULL DEFAULT 0,
    "revision" INTEGER NOT NULL DEFAULT 0,
    "mistakes" INTEGER NOT NULL DEFAULT 0,
    "units" INTEGER NOT NULL DEFAULT 0,
    "finishedAt" TIMESTAMP(3),

    CONSTRAINT "LearningAttempt_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "easy_viet"."LearningSubmission" (
    "attemptId" TEXT NOT NULL,
    "revision" INTEGER NOT NULL,
    "slideId" TEXT NOT NULL,
    "optionId" TEXT,
    "correct" BOOLEAN,

    CONSTRAINT "LearningSubmission_pkey" PRIMARY KEY ("attemptId","revision")
);

-- CreateIndex
CREATE INDEX "Verification_identifier_idx" ON "easy_viet"."Verification"("identifier");

-- CreateIndex
CREATE UNIQUE INDEX "LearningAttempt_progressId_number_key" ON "easy_viet"."LearningAttempt"("progressId", "number");

-- AddForeignKey
ALTER TABLE "easy_viet"."LearningAttempt" ADD CONSTRAINT "LearningAttempt_progressId_fkey" FOREIGN KEY ("progressId") REFERENCES "easy_viet"."UserNodeProgress"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "easy_viet"."LearningSubmission" ADD CONSTRAINT "LearningSubmission_attemptId_fkey" FOREIGN KEY ("attemptId") REFERENCES "easy_viet"."LearningAttempt"("id") ON DELETE CASCADE ON UPDATE CASCADE;

ALTER TABLE easy_viet."LearningAttempt"
  ADD CONSTRAINT valid_run CHECK (number > 0 AND "cursor" >= 0 AND revision >= "cursor"
    AND mistakes BETWEEN 0 AND revision AND units >= 0);
ALTER TABLE easy_viet."LearningSubmission"
  ADD CONSTRAINT valid_submission CHECK (revision >= 0 AND (("optionId" IS NULL) = (correct IS NULL)));

ALTER TABLE easy_viet."Verification" ENABLE ROW LEVEL SECURITY;
ALTER TABLE easy_viet."LearningAttempt" ENABLE ROW LEVEL SECURITY;
ALTER TABLE easy_viet."LearningSubmission" ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON easy_viet."Verification", easy_viet."LearningAttempt", easy_viet."LearningSubmission" FROM PUBLIC;
DO $private$
DECLARE client_role text;
BEGIN
  FOR client_role IN SELECT rolname FROM pg_roles WHERE rolname IN ('anon','authenticated','service_role')
  LOOP
    EXECUTE format('REVOKE ALL ON easy_viet."Verification", easy_viet."LearningAttempt", easy_viet."LearningSubmission" FROM %I', client_role);
  END LOOP;
END
$private$;
COMMIT;
