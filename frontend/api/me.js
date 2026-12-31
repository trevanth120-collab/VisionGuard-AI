
import { verifySession } from '../lib/auth.js'

export async function GET(request) {
  const authenticated = verifySession(request)

  if (!authenticated) {
    return Response.json(
      { authenticated: false },
      {
        status: 401,
        headers: {
          'Cache-Control': 'no-store'
        }
      }
    )
  }

  return Response.json(
    { authenticated: true },
    {
      status: 200,
      headers: {
        'Cache-Control': 'no-store'
      }
    }
  )
}
