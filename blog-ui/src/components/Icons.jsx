// One icon set, one size, one stroke. 16px at 1.5.
const base = (size) => ({
  width: size,
  height: size,
  viewBox: '0 0 24 24',
  fill: 'none',
  stroke: 'currentColor',
  strokeWidth: 1.5,
  strokeLinecap: 'round',
  strokeLinejoin: 'round',
  'aria-hidden': true,
})

export const IconArrow = ({ size = 16 }) => (
  <svg {...base(size)}>
    <path d="M5 12h14M12 5l7 7-7 7" />
  </svg>
)

export const IconBack = ({ size = 16 }) => (
  <svg {...base(size)}>
    <path d="M19 12H5M12 19l-7-7 7-7" />
  </svg>
)

export const IconMenu = ({ size = 18 }) => (
  <svg {...base(size)}>
    <path d="M4 7h16M4 12h16M4 17h16" />
  </svg>
)

export const IconTerminal = ({ size = 18 }) => (
  <svg {...base(size)}>
    <rect x="3" y="4" width="18" height="16" rx="2" />
    <path d="M7 9l3 3-3 3M13 15h4" />
  </svg>
)

export const IconGamepad = ({ size = 18 }) => (
  <svg {...base(size)}>
    <path d="M7 11h4M9 9v4M15.5 10.5h.01M18 12.5h.01" />
    <path d="M17.3 5H6.7a4 4 0 0 0-3.98 3.6L2 14.5A2.5 2.5 0 0 0 6.3 16.6L8 15h8l1.7 1.6a2.5 2.5 0 0 0 4.3-2.1l-.72-5.9A4 4 0 0 0 17.3 5Z" />
  </svg>
)

export const IconShield = ({ size = 18 }) => (
  <svg {...base(size)}>
    <path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10Z" />
  </svg>
)
