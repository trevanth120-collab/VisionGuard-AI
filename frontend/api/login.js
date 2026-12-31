
import {
  verifyCredentials,
  createSessionToken,
  SESSION_COOKIE_NAME,
  SESSION_MAX_AGE
} from '../lib/auth.js'

export async function POST(request) {
  try {
    const body = await request.json()

    const { username, password } = body

    if (
      typeof username !== 'string' ||
      typeof password !== 'string'
    ) {
      return Response.json(
        { detail: 'Username and password are required.' },
        { status: 400 }
      )
    }

    if (!verifyCredentials(username, password)) {
      return Response.json(
        { detail: 'Invalid username or password.' },
        { status: 401 }
      )
    }

    const token = createSessionToken()

    return Response.json(
      { authenticated: true, message: 'Login successful.' },
      {
        status: 200,
        headers: {
          'Set-Cookie':
            `${SESSION_COOKIE_NAME}=${token}; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=${SESSION_MAX_AGE}`,
          'Cache-Control': 'no-store'
        }
      }
    )

  } catch (error) {
    console.error('Login API error:', error)

    return Response.json(
      { detail: 'Login service unavailable.' },
      { status: 500 }
    )
  }
}
