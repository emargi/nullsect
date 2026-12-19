import { Link } from 'react-router-dom'
import { fetchHome } from '../lib/api.js'
import { useApi } from '../lib/useApi.js'
import PostCard from './PostCard.jsx'
import { IconArrow } from '../components/Icons.jsx'

/** The one bright moment on the page: a real log, not a decoration. */
function LogPanel({ featured, total, loading }) {
  return (
    <div className="log" aria-hidden="true">
      <div className="log-head">
        <span>nullsect.log</span>
        <span>{loading ? 'reading' : 'tail -f'}</span>
      </div>
      <div className="log-body">
        <div className="log-line">
          <span className="log-prompt">$</span>ls -1 posts/ | wc -l
        </div>
        <div className="log-line">
          <span className="log-prompt">&gt;</span>
          <span className="log-count">{loading ? '—' : total}</span> entries
        </div>
        <div className="log-line">
          <span className="log-prompt">$</span>tail -n 1 posts/
        </div>
        {featured ? (
          <div className="log-entry">
            <span className="log-time">{featured.date}</span>
            <span>
              <span className="log-slug">{featured.slug}</span>
              <br />
              <span style={{ color: 'var(--fg-3)' }}>
                {featured.read_time} · {featured.tag}
              </span>
            </span>
          </div>
        ) : (
          <div className="log-line">
            <span className="log-prompt">&gt;</span>
            waiting
          </div>
        )}
        <div className="log-line">
          <span className="log-prompt">$</span>
          <span className="caret" />
        </div>
      </div>
    </div>
  )
}

export default function Home() {
  const { data, loading, error } = useApi((signal) => fetchHome({ signal }), [])

  const featured = data?.featured ?? null
  const latest = data?.latest ?? []
  const total = data?.total ?? 0

  return (
    <div className="page-enter">
      <section className="hero">
        <div className="wrap">
          <div className="hero-grid">
            <div>
              <span className="kicker">
                <span className="dot" />
                field notes by EMARGI
              </span>
              <h1>Linux, security and hardware, written from the terminal</h1>
              <p className="lede">
                What I actually run, break and measure. Distro notes, network
                audits, shader caches and the configs I can explain line by line.
              </p>
              <div className="hero-actions">
                <Link to="/posts" className="btn btn-primary">
                  Read the posts <IconArrow />
                </Link>
                <Link to="/about" className="btn btn-ghost">
                  About EMARGI
                </Link>
              </div>
              <div className="hero-meta">
                <span>
                  <span className="dot" />
                  {loading ? '—' : total} posts published
                </span>
                <span>no sponsors</span>
                <span>no listicles</span>
              </div>
            </div>

            <LogPanel featured={featured} total={total} loading={loading} />
          </div>
        </div>
      </section>

      {error && (
        <section className="section">
          <div className="wrap">
            <p className="api-error">Could not load posts — {error.message}</p>
          </div>
        </section>
      )}

      {featured && (
        <section className="section">
          <div className="wrap">
            <div className="section-head">
              <h2>Latest</h2>
              <span className="count">1 of {total}</span>
            </div>
            <div className="featured">
              <div>
                <span className={`tag tag-${featured.tag}`}>{featured.tag}</span>
                <h3>{featured.title}</h3>
                <p>{featured.excerpt}</p>
                <Link to={`/posts/${featured.slug}`} className="btn btn-primary">
                  Open post <IconArrow />
                </Link>
              </div>
              <dl className="spec">
                <div className="spec-row">
                  <dt>published</dt>
                  <dd>{featured.date}</dd>
                </div>
                <div className="spec-row">
                  <dt>topic</dt>
                  <dd className="cap">{featured.tag}</dd>
                </div>
                <div className="spec-row">
                  <dt>read time</dt>
                  <dd>{featured.read_time}</dd>
                </div>
                <div className="spec-row">
                  <dt>status</dt>
                  <dd>published</dd>
                </div>
              </dl>
            </div>
          </div>
        </section>
      )}

      {latest.length > 0 && (
        <section className="section alt">
          <div className="wrap">
            <div className="section-head">
              <h2>Recent</h2>
              <Link to="/posts" className="count" style={{ color: 'var(--fg-2)' }}>
                all posts
              </Link>
            </div>
            <div className="grid">
              {latest.map((p) => (
                <PostCard key={p.slug} post={p} />
              ))}
            </div>
          </div>
        </section>
      )}
    </div>
  )
}
