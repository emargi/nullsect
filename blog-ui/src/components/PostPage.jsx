import { useEffect } from 'react'
import { useParams, Link, Navigate } from 'react-router-dom'
import { fetchPost } from '../lib/api.js'
import { useApi } from '../lib/useApi.js'
import { fmtDate } from './PostCard.jsx'
import { IconBack } from '../components/Icons.jsx'

function Block({ b }) {
  switch (b.t) {
    case 'h2':
      return <h2>{b.v}</h2>
    case 'p':
      return <p>{b.v}</p>
    case 'quote':
      return <blockquote>{b.v}</blockquote>
    case 'hr':
      return <hr />
    case 'pre':
      return (
        <pre>
          <code>{b.v}</code>
        </pre>
      )
    case 'ul':
      return (
        <ul>
          {b.items.map((it, i) => (
            <li key={i}>{it}</li>
          ))}
        </ul>
      )
    default:
      return null
  }
}

export default function PostPage() {
  const { slug } = useParams()
  const { data: post, loading, error } = useApi(
    (signal) => fetchPost(slug, { signal }),
    [slug],
  )

  useEffect(() => {
    window.scrollTo(0, 0)
    if (post) document.title = `${post.title} // NULLSECT`
  }, [post])

  if (error?.status === 404) return <Navigate to="/posts" replace />

  if (loading) {
    return (
      <article className="post page-enter">
        <p className="api-loading">opening post</p>
      </article>
    )
  }

  if (error) {
    return (
      <article className="post page-enter">
        <Link to="/posts" className="back-link">
          <IconBack /> all posts
        </Link>
        <p className="api-error">Could not load this post — {error.message}</p>
      </article>
    )
  }

  if (!post) return null

  return (
    <article className="post page-enter">
      <Link to="/posts" className="back-link">
        <IconBack /> all posts
      </Link>
      <span className={`tag tag-${post.tag}`}>{post.tag}</span>
      <h1>{post.title}</h1>
      <div className="post-meta">
        <span>EMARGI</span>
        <span className="sep">·</span>
        <span>{fmtDate(post.date)}</span>
        <span className="sep">·</span>
        <span>{post.read_time}</span>
      </div>
      <div className="article">
        {post.body.map((b, i) => (
          <Block key={i} b={b} />
        ))}
      </div>
    </article>
  )
}
