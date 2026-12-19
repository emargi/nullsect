/**
 * Netlify function proxy for /api/*
 *
 * Netlify hosts the built SPA but cannot run Django, so the API lives on a
 * separate server and this function forwards API calls to it. The secret
 * X-API-Key is attached here, server-side, from the NETLIFY site env var
 * BLOG_API_KEY — it never ships to the browser.
 */

const TARGET = (process.env.API_PROXY_TARGET || '').replace(/\/+$/, '')

// Backend URLs may include the /api prefix (e.g. https://host/api) or not
// (e.g. https://host); normalize so the forwarded path always has it once.
function backendUrl(path) {
  const url = new URL(path, TARGET)
  if (!url.pathname.startsWith('/api')) {
    url.pathname = `/api${url.pathname === '/' ? '' : url.pathname}`
  }
  return url.toString()
}

function isAllowed(origin) {
  if (!origin) return true
  try {
    return new URL(origin).hostname === new URL(TARGET).hostname
  } catch {
    return false
  }
}

exports.handler = async (event) => {
  if (event.httpMethod === 'OPTIONS') {
    return {
      statusCode: 204,
      headers: {
        'Access-Control-Allow-Origin': event.headers.origin || '',
        'Access-Control-Allow-Methods': 'GET, OPTIONS',
        'Access-Control-Allow-Headers': 'Accept',
        'Access-Control-Max-Age': '86400',
      },
      body: '',
    }
  }

  if (event.httpMethod !== 'GET') {
    return { statusCode: 405, body: 'Method Not Allowed' }
  }

  if (!TARGET) {
    return {
      statusCode: 502,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        detail: 'API_PROXY_TARGET is not configured on this site.',
      }),
    }
  }

  if (!isAllowed(event.headers.origin)) {
    return {
      statusCode: 403,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ detail: 'Origin not allowed.' }),
    }
  }

  // The redirect delivers /api/... as the function path; rebuild the full
  // path the browser asked for.
  const path = `/api${event.path}${event.rawQueryString ? `?${event.rawQueryString}` : ''}`

  let res
  try {
    res = await fetch(backendUrl(path), {
      headers: {
        Accept: 'application/json',
        'X-API-Key': process.env.BLOG_API_KEY || '',
        'User-Agent': 'nullsect-netlify-proxy',
      },
    })
  } catch {
    return {
      statusCode: 502,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ detail: 'Could not reach the blog API.' }),
    }
  }

  const body = await res.text()
  const headers = {
    'Content-Type': res.headers.get('Content-Type') || 'application/json',
    'Cache-Control': 'public, max-age=60',
  }
  if (event.headers.origin && isAllowed(event.headers.origin)) {
    headers['Access-Control-Allow-Origin'] = event.headers.origin
  }

  return { statusCode: res.status, headers, body }
}
