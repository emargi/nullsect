import { useState } from 'react'
import { NavLink, Link } from 'react-router-dom'
import { IconMenu } from './Icons.jsx'

export default function Header() {
  const [open, setOpen] = useState(false)
  const close = () => setOpen(false)

  return (
    <header className="site-header">
      <div className="header-inner">
        <Link to="/" className="logo" onClick={close} aria-label="NULLSECT home">
          <span className="logo-mark" aria-hidden="true">▞</span>
          <span>
            NULL<span className="accent">SECT</span>{' '}
            <span className="divider">/</span>{' '}
            <span className="by">EMARGI</span>
          </span>
        </Link>

        <button
          className="menu-btn"
          onClick={() => setOpen((o) => !o)}
          aria-expanded={open}
          aria-label={open ? 'Close menu' : 'Open menu'}
        >
          <IconMenu />
        </button>

        <nav className={`nav ${open ? 'open' : ''}`} aria-label="Main">
          <NavLink to="/" end className="nav-link" onClick={close}>
            home
          </NavLink>
          <NavLink to="/posts" className="nav-link" onClick={close}>
            posts
          </NavLink>
          <NavLink to="/about" className="nav-link" onClick={close}>
            about
          </NavLink>
        </nav>
      </div>
      {/* data-deploy: bump on each deploy to verify the new build reached the browser */}
      <span data-deploy="2026-12-19" hidden aria-hidden="true" />
    </header>
  )
}
