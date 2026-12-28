// No external calls, no changes to the database, no secret logging.
import { pathToFileURL } from 'node:url'

export function checkStaging(env) {
  const missing = []
  const validate = (name, fn) => {
    try {
      if (!fn(env[name])) missing.push(name)
    } catch {
      missing.push(name)
    }
  }
  validate('BETTER_AUTH_URL', (value) => {
    const origin = new URL(value)
    return (
      origin.protocol === 'https:' &&
      origin.origin === value &&
      !['localhost', '127.0.0.1', '[::1]'].includes(origin.hostname)
    )
  })
  validate('BETTER_AUTH_SECRET', (s) => s?.trim().length >= 32)
  validate('GOOGLE_CLIENT_ID', (s) => /^[a-zA-Z0-9-]+\.apps\.googleusercontent\.com$/.test(s))
  validate('GOOGLE_CLIENT_SECRET', (s) => s?.trim() && s !== 'smoke')
  validate('DATABASE_URL', (s) => {
    const u = new URL(s)
    const project = 'qnbivmgqfmvbzjfshuec'
    const target =
      u.hostname === 'db.' + project + '.supabase.co' ||
      (u.hostname.endsWith('.pooler.supabase.com') && u.username.endsWith('.' + project))
    return (
      target &&
      ['postgresql:', 'postgres:'].includes(u.protocol) &&
      u.username &&
      u.password &&
      u.pathname === '/postgres' &&
      u.searchParams.getAll('schema').join() === 'easy_viet' &&
      ['require', 'verify-full'].includes(u.searchParams.getAll('sslmode').join())
    )
  })
  for (const k of Object.keys(env)) {
    if (
      env[k] &&
      (/^(CREEM_TEST_|EV_BROWSER_SMOKE|NEXT_PUBLIC_(DATABASE_URL|GOOGLE_CLIENT_SECRET|BETTER_AUTH_SECRET))/.test(
        k,
      ) ||
        (k === 'NODE_OPTIONS' && env[k].includes('google-provider')))
    )
      missing.push(k)
  }
  return missing
}
if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  const invalid = checkStaging(process.env)
  if (invalid.length) {
    console.error('Missing, invalid or forbidden staging variables', invalid.join(', '))
    process.exitCode = 1
  } else
    console.log(
      'Environment format OK. Google callback',
      process.env.BETTER_AUTH_URL + '/api/auth/callback/google',
    )
}
