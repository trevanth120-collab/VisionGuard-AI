
import { SESSION_COOKIE_NAME } from '../lib/auth.js'

export async function POST() {
  return Response.json(
    {
      authenticated: false,
      message: 'Logged out successfully.'
    },
    {
      status: 200,
      headers: {
        'Set-Cookie':
          `${SESSION_COOKIE_NAME}=; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=0`,
        'Cache-Control': 'no-store'
      }
    }
  )
}
