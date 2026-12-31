
import { verifySession } from '../lib/auth.js'

const CLOUD_API_URL = 'https://visionguard-ai-52wz.onrender.com'

export async function GET(request) {
  // Verify admin session first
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
    const response = await fetch(`${CLOUD_API_URL}/analytics`, {
      headers: {
        'X-API-Key': apiKey
      },
      cache: 'no-store'
    })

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
    console.error('Analytics proxy error:', error)

    return Response.json(
      { detail: 'Cloud analytics service unavailable.' },
      { status: 502 }
    )
  }
}
