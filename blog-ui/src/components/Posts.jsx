import { useState, useEffect } from 'react'
import PostCard from '../components/PostCard.jsx'
import { fetchPosts, fetchTags } from '../lib/api.js'
import { useApi } from '../lib/useApi.js'

export default function Posts() {
  const [active, setActive] = useState('all')

  const tagsQuery = useApi((signal) => fetchTags({ signal }), [])
  const postsQuery = useApi(
    (signal) => fetchPosts({ tag: active, signal }),
    [active],
  )

  const tags = tagsQuery.data ?? []
  const posts = postsQuery.data ?? []
  const filters = ['all', ...tags.map((t) => t.slug)]

  useEffect(() => {
    document.title = 'Posts // NULLSECT'
  }, [])

  return (
    <div className="page-enter" style={{ padding: '128px 0 96px' }}>
      <div className="wrap">
        <div className="section-head">
          <div>
            <span className="kicker">archive</span>
            <h1
              style={{
                fontSize: 'clamp(1.6rem, 3.4vw, 2.25rem)',
                fontWeight: 500,
                letterSpacing: '-0.02em',
                marginTop: 8,
              }}
            >
              All posts
            </h1>
          </div>
          <span className="count">
            {postsQuery.loading ? '—' : posts.length} entries
          </span>
        </div>

        <div className="filter-bar" role="group" aria-label="Filter by topic">
          {filters.map((f) => (
            <button
              key={f}
              className={`chip ${active === f ? 'active' : ''}`}
              onClick={() => setActive(f)}
              aria-pressed={active === f}
            >
              {f}
            </button>
          ))}
        </div>

        {postsQuery.error && (
          <p className="api-error">
            Could not load posts — {postsQuery.error.message}
          </p>
        )}

        {postsQuery.loading && <p className="api-loading">reading entries</p>}

        {!postsQuery.loading && !postsQuery.error && posts.length === 0 && (
          <p className="api-loading">no entries for this topic</p>
        )}

        <div className="grid">
          {posts.map((p) => (
            <PostCard key={p.slug} post={p} />
          ))}
        </div>
      </div>
    </div>
  )
}
