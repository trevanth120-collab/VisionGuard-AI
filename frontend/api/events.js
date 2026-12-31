
import { verifySession } from '../lib/auth.js'

const CLOUD_API_URL = 'https://visionguard-ai-52wz.onrender.com'

export async function GET(request) {
  // Verify admin session
  if (!verifySession(request)) {
    return Response.json(
      { detail: 'Unauthorized. Please log in.' },
      {
        status: 401,
        headers: { 'Cache-Control': 'no-store' }
      }
    )
  }

  const apiKey = process.env.VISIONGUARD_API_KEY

  if (!apiKey) {
    return Response.json(
      { detail: 'Server API key is not configured.' },
      { status: 500 }
    )
  }

  try {
    const incomingUrl = new URL(request.url)

    const allowedParams = [
      'tracking_id',
      'event_type',
      'page',
      'limit'
    ]

    const params = new URLSearchParams()

    for (const key of allowedParams) {
      const value = incomingUrl.searchParams.get(key)

      if (value !== null) {
        params.set(key, value)
      }
    }

    const response = await fetch(
      `${CLOUD_API_URL}/events?${params.toString()}`,
      {
        headers: {
          'X-API-Key': apiKey
        },
        cache: 'no-store'
      }
    )

    const data = await response.text()

    return new Response(data, {
      status: response.status,
      headers: {
        'Content-Type':
          response.headers.get('content-type') || 'application/json',
        'Cache-Control': 'no-store'
      }
    })

  } catch (error) {
    console.error('Events proxy error:', error)

    return Response.json(
      { detail: 'Cloud events service unavailable.' },
      { status: 502 }
    )
  }
}
