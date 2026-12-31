
import {
  createHmac,
  randomBytes,
  timingSafeEqual
} from 'node:crypto'

export const SESSION_COOKIE_NAME = 'vg_session'
export const SESSION_MAX_AGE = 8 * 60 * 60

function safeCompare(value1, value2) {
  const a = Buffer.from(String(value1 ?? ''))
  const b = Buffer.from(String(value2 ?? ''))

  if (a.length !== b.length) {
    return false
  }

  return timingSafeEqual(a, b)
}

function getSessionSecret() {
  return process.env.SESSION_SECRET
}

export function verifyCredentials(username, password) {
  const expectedUsername = process.env.DASHBOARD_USERNAME
  const expectedPassword = process.env.DASHBOARD_PASSWORD

  if (!expectedUsername || !expectedPassword) {
    return false
  }

  return (
    safeCompare(username, expectedUsername) &&
    safeCompare(password, expectedPassword)
  )
}

export function createSessionToken() {
  const secret = getSessionSecret()

  if (!secret) {
    throw new Error('Session secret is not configured.')
  }

  const expiresAt =
    Math.floor(Date.now() / 1000) + SESSION_MAX_AGE

  const nonce = randomBytes(16).toString('hex')
  const payload = `${expiresAt}.${nonce}`

  const signature = createHmac('sha256', secret)
    .update(payload)
    .digest('base64url')

  return `${payload}.${signature}`
}

export function verifySession(request) {
  const secret = getSessionSecret()

  if (!secret) return false

  const cookieHeader = request.headers.get('cookie') || ''

  const cookie = cookieHeader
    .split(';')
    .map(item => item.trim())
    .find(item => item.startsWith(`${SESSION_COOKIE_NAME}=`))

  if (!cookie) return false

  const token = cookie.slice(SESSION_COOKIE_NAME.length + 1)
  const parts = token.split('.')

  if (parts.length !== 3) return false

  const [expiresAt, nonce, signature] = parts

  if (
    !/^\d+$/.test(expiresAt) ||
    !/^[a-f0-9]{32}$/.test(nonce)
  ) {
    return false
  }

  if (Number(expiresAt) <= Math.floor(Date.now() / 1000)) {
    return false
  }

  const payload = `${expiresAt}.${nonce}`

  const expectedSignature = createHmac('sha256', secret)
    .update(payload)
    .digest('base64url')

  return safeCompare(signature, expectedSignature)
}
