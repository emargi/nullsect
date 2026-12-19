import { Link } from 'react-router-dom'

export const fmtDate = (iso) =>
  new Date(iso + 'T00:00:00').toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  })

export default function PostCard({ post }) {
  return (
    <Link
      to={`/posts/${post.slug}`}
      className="card"
      aria-label={`Read: ${post.title}`}
    >
      <div className="card-top">
        <span className={`tag tag-${post.tag}`}>{post.tag}</span>
        <span className="card-date">{fmtDate(post.date)}</span>
      </div>
      <h3>{post.title}</h3>
      <p className="excerpt">{post.excerpt}</p>
      <div className="card-foot">
        <span>{post.read_time}</span>
        <span className="read-link">read</span>
      </div>
    </Link>
  )
}
