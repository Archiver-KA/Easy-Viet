import { checkStaging } from '../scripts/check-staging.mjs'
import { test } from 'node:test'
import assert from 'node:assert/strict'
test('staging rejects test providers, insecure origins, wrong project and missing configuration', () => {
  const env = {
    BETTER_AUTH_URL: 'https://stage.example.invalid',
    BETTER_AUTH_SECRET: 'x'.repeat(40),
    GOOGLE_CLIENT_ID: '123-example.apps.googleusercontent.com',
    GOOGLE_CLIENT_SECRET: 'synthetic',
    DATABASE_URL:
      'postgresql://example:synthetic@db.qnbivmgqfmvbzjfshuec.supabase.co/postgres?schema=easy_viet&sslmode=require',
  }
  assert.deepEqual(checkStaging(env), [])
  assert.equal(checkStaging({}).length, 5)
  for (const [name, value] of Object.entries({
    DATABASE_URL: env.DATABASE_URL.replace('qnbivmgqfmvbzjfshuec', 'another'),
    GOOGLE_CLIENT_ID: 'smoke',
    GOOGLE_CLIENT_SECRET: 'smoke',
    CREEM_TEST_WEBHOOK_SECRET: 'sample',
    NEXT_PUBLIC_BETTER_AUTH_SECRET: 'example',
    BETTER_AUTH_URL: 'http://127.0.0.1:3127',
    NODE_OPTIONS: '--import ./tests/google-provider.mjs',
  })) {
    assert.deepEqual(checkStaging({ ...env, [name]: value }), [name])
  }
})
