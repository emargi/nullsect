import { Routes, Route } from 'react-router-dom'
import Header from './components/Header.jsx'
import Home from './components/Home.jsx'
import Posts from './components/Posts.jsx'
import PostPage from './components/PostPage.jsx'
import About from './components/About.jsx'

function Footer() {
  return (
    <footer className="site-footer">
      <div className="footer-inner">
        <span>
          © {new Date().getFullYear()} NULLSECT · EMARGI
        </span>
        <nav className="footer-links" aria-label="Footer">
          <a href="https://github.com/emargi" target="_blank" rel="noreferrer">github</a>
          <a href="https://t.me/emargie" target="_blank" rel="noreferrer">telegram</a>
          <a
            href="#top"
            onClick={(e) => {
              e.preventDefault()
              window.scrollTo({ top: 0, behavior: 'smooth' })
            }}
          >
            top
          </a>
        </nav>
      </div>
    </footer>
  )
}

export default function App() {
  return (
    <div id="top">
      <Header />
      <main>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/posts" element={<Posts />} />
          <Route path="/posts/:slug" element={<PostPage />} />
          <Route path="/about" element={<About />} />
          <Route
            path="*"
            element={
              <div className="not-found">
                <div>
                  <h1>404</h1>
                  <p style={{ color: 'var(--fg-2)', margin: '12px 0 24px' }}>
                    no such page
                  </p>
                </div>
              </div>
            }
          />
        </Routes>
      </main>
      <Footer />
    </div>
  )
}
