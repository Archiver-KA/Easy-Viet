// Test process preload only. The actual app still runs Better Auth's callback,
// state cookie, token exchange and Google signature verification.
import { generateKeyPairSync, sign, createHash } from 'node:crypto'
import assert from 'node:assert/strict'
assert.equal(process.env.GOOGLE_CLIENT_ID, 'smoke')
assert.equal(process.env.GOOGLE_CLIENT_SECRET, 'smoke')
assert.equal(process.env.BETTER_AUTH_URL, 'http://127.0.0.1:3127')
const url = new URL(process.env.DATABASE_URL)
assert.equal(url.hostname, '127.0.0.1')
assert.equal(url.pathname, '/ev_b02_test')
const { privateKey, publicKey } = generateKeyPairSync('rsa', { modulusLength: 2048 })
const kid = 'isolated-smoke'
const encode = (o) => Buffer.from(JSON.stringify(o)).toString('base64url')
const real = globalThis.fetch
globalThis.fetch = async (input, init) => {
  const href = String(input?.url ?? input)
  if (href === 'https://www.googleapis.com/oauth2/v3/certs')
    return Response.json({
      keys: [{ ...publicKey.export({ format: 'jwk' }), kid, alg: 'RS256', use: 'sig' }],
    })
  if (href === 'https://oauth2.googleapis.com/token') {
    const form = new URLSearchParams(await new Request(input, init).text())
    const challenge = createHash('sha256').update(form.get('code_verifier')).digest('base64url')
    if (
      form.get('code') !== 'test-' + challenge ||
      form.get('redirect_uri') !== process.env.BETTER_AUTH_URL + '/api/auth/callback/google'
    )
      return Response.json({ error: 'invalid_grant' }, { status: 400 })
    const iat = Math.floor(Date.now() / 1000)
    const message =
      encode({ kid, alg: 'RS256', typ: 'JWT' }) +
      '.' +
      encode({
        sub: 'test-google-user',
        iat,
        exp: iat + 300,
        aud: 'smoke',
        iss: 'https://accounts.google.com',
        email: 'oauth@example.invalid',
        email_verified: true,
        name: 'Minh',
      })
    const token =
      message + '.' + sign('RSA-SHA256', Buffer.from(message), privateKey).toString('base64url')
    return Response.json({
      access_token: 'test-access',
      id_token: token,
      token_type: 'Bearer',
      expires_in: 300,
    })
  }
  if (/^https?:/.test(href) && new URL(href).hostname !== '127.0.0.1')
    throw Error('Unexpected external request')
  return real(input, init)
}
