/**
 * API client for the NULLSECT blog.
 *
 * The browser never talks to Django directly and never sees the API key.
 * Every request goes to a same-origin path (/api/...) which the dev server
 * (and, in production, the web server) proxies to Django with the secret
 * X-API-Key header attached server-side.
 */

const BASE = '/api'

class ApiError extends Error {
  constructor(message, status, payload) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.payload = payload
  }
}

async function request(path, { signal } = {}) {
  let res
  try {
    res = await fetch(`${BASE}${path}`, {
      signal,
      headers: { Accept: 'application/json' },
    })
  } catch (err) {
    if (err.name === 'AbortError') throw err
    throw new ApiError('Could not reach the blog API.', 0, null)
  }

  if (!res.ok) {
    let payload = null
    try {
      payload = await res.json()
    } catch {
      /* non-JSON error body */
    }
    throw new ApiError(
      payload?.detail || `Request failed (${res.status}).`,
      res.status,
      payload,
    )
  }

  return res.json()
}

/**
 * The API paginates with LimitOffsetPagination, so list responses look like
 * {count, next, previous, results}. `results` is the useful part.
 */
function unwrapList(payload) {
  if (Array.isArray(payload)) return payload
  return payload?.results ?? []
}

/** GET /api/posts/ — optional tag filter. */
export async function fetchPosts({ tag, signal } = {}) {
  const query = tag && tag !== 'all' ? `?tag=${encodeURIComponent(tag)}` : ''
  const payload = await request(`/posts/${query}`, { signal })
  return unwrapList(payload)
}

/** GET /api/posts/{slug}/ — full post including body blocks. */
export function fetchPost(slug, { signal } = {}) {
  return request(`/posts/${encodeURIComponent(slug)}/`, { signal })
}

/** GET /api/posts/home/ — {featured, latest, total}. */
export function fetchHome({ signal } = {}) {
  return request('/posts/home/', { signal })
}

/** GET /api/tags/ — [{slug, label}]. */
export async function fetchTags({ signal } = {}) {
  const payload = await request('/tags/', { signal })
  return unwrapList(payload)
}

export { ApiError }
