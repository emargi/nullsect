import { useEffect } from 'react'
import {
  IconTerminal,
  IconGamepad,
  IconShield,
} from '../components/Icons.jsx'

const GITHUB = 'https://github.com/emargi'
const TELEGRAM = 'https://t.me/emargie'

export default function About() {
  useEffect(() => {
    document.title = 'About // NULLSECT'
  }, [])

  return (
    <div className="page-enter" style={{ padding: '128px 0 96px' }}>
      <div className="wrap">
        <span className="kicker">whoami</span>
        <h1
          style={{
            fontSize: 'clamp(1.6rem, 3.4vw, 2.25rem)',
            fontWeight: 500,
            letterSpacing: '-0.02em',
            lineHeight: 1.2,
            margin: '10px 0 20px',
            maxWidth: '26ch',
          }}
        >
          Mohamadreza, computer engineering student
        </h1>
        <p style={{ color: 'var(--fg-2)', maxWidth: '62ch', marginBottom: 20 }}>
          I started writing Python and installing Linux at 14 and never really
          stopped. Since then it has been the same loop: build something, break
          it, then dig through the logs until I understand why.
        </p>
        <p style={{ color: 'var(--fg-2)', maxWidth: '62ch', marginBottom: 48 }}>
          This is where I write it down. No sponsors, no listicles, no &quot;10
          tools you must use&quot;. Just the systems I actually run and the
          things I learn the slow way.
        </p>

        <div className="about-grid">
          <div className="about-card">
            <IconTerminal />
            <h3>Python and tooling</h3>
            <p>
              The language I started with, and still where most of my
              scripts begin. Small tools that solve one problem and stay
              readable six months later.
            </p>
          </div>
          <div className="about-card">
            <IconShield />
            <h3>Linux and systems</h3>
            <p>
              Debian is what I run day to day: boring on purpose, and predictable
              when something breaks. I care about boot times, kernel logs, and
              configs I can explain line by line.
            </p>
          </div>
          <div className="about-card">
            <IconGamepad />
            <h3>Games and hardware</h3>
            <p>
              Red Dead Redemption 2 is the one I keep coming back to. I care more
              about frame time than peak frame rate, which is why hardware notes
              here come with numbers.
            </p>
          </div>
        </div>

        <div className="about-block">
          <h2 className="about-h2">What I write about</h2>
          <div className="about-topics">
            <span className="tag tag-linux">linux</span>
            <span className="tag tag-gaming">gaming</span>
            <span className="tag tag-security">security</span>
            <span className="tag tag-hardware">hardware</span>
            <span className="tag tag-network">network</span>
            <span className="tag tag-tools">tools</span>
            <span className="tag tag-code">code</span>
          </div>
        </div>

        <div className="log about-log">
          <div className="log-head">
            <span>contact.log</span>
            <span>tail -f</span>
          </div>
          <div className="log-body">
            <div className="log-line">
              <span className="log-prompt">$</span>contact --list
            </div>
            <div className="log-line">
              <span className="log-prompt">&gt;</span>
              <a href={GITHUB} target="_blank" rel="noreferrer">
                github.com/emargi
              </a>
              <span className="log-note">more of my work</span>
            </div>
            <div className="log-line">
              <span className="log-prompt">&gt;</span>
              <a href={TELEGRAM} target="_blank" rel="noreferrer">
                t.me/emargie
              </a>
              <span className="log-note">say hi</span>
            </div>
            <div className="log-line">
              <span className="log-prompt">$</span>
              <span className="caret" />
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}