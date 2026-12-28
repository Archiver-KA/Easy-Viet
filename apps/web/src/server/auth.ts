import { betterAuth } from 'better-auth'
import { prismaAdapter } from 'better-auth/adapters/prisma'
import { db } from '@easy-viet/db'

function env(key: string) {
  const value = process.env[key]
  if (!value) throw new Error('Missing server configuration: ' + key)
  return value
}
export function baseURL() {
  const url = new URL(env('BETTER_AUTH_URL'))
  if (
    url.origin !== env('BETTER_AUTH_URL') ||
    (url.protocol !== 'https:' &&
      !(url.protocol === 'http:' && ['localhost', '127.0.0.1'].includes(url.hostname)))
  ) {
    throw new Error('Invalid web origin')
  }
  return url.origin
}
function configure() {
  const secret = env('BETTER_AUTH_SECRET')
  if (secret.length < 32) throw new Error('Invalid session secret')
  return betterAuth({
    baseURL: baseURL(),
    secret,
    onAPIError: { errorURL: baseURL() + '/?login=failed' },
    database: prismaAdapter(db, { provider: 'postgresql', transaction: true }),
    socialProviders: {
      google: { clientId: env('GOOGLE_CLIENT_ID'), clientSecret: env('GOOGLE_CLIENT_SECRET') },
    },
    account: {
      fields: { accessTokenExpiresAt: 'expiresAt' },
      encryptOAuthTokens: true,
      accountLinking: { enabled: false },
    },
    session: { cookieCache: { enabled: false }, disableSessionRefresh: true },
    advanced: { useSecureCookies: baseURL().startsWith('https:') },
    telemetry: { enabled: false },
  })
}
let instance: ReturnType<typeof configure> | undefined
export function auth() {
  return (instance ??= configure())
}
