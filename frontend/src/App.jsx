import { useEffect, useState } from 'react'

import Chat from './Chat'
import Home from './Home'
import Network from './Network'

export default function App() {
  const [page, setPage] = useState(window.location.hash)
  const [theme, setTheme] = useState(() => {
    try {
      return localStorage.getItem('theme') || 'dark'
    } catch {
      return 'dark'
    }
  })

  useEffect(() => {
    const onChange = () => setPage(window.location.hash)
    window.addEventListener('hashchange', onChange)
    return () => window.removeEventListener('hashchange', onChange)
  }, [])

  useEffect(() => {
    document.documentElement.dataset.theme = theme
    try {
      localStorage.setItem('theme', theme)
    } catch {
      // storage is blocked: the theme just won't be remembered
    }
  }, [theme])

  const toggle = () => setTheme(theme === 'dark' ? 'light' : 'dark')
  const chat = page === '#chat'

  return (
    <>
      <Network theme={theme} />
      {!chat && <Home theme={theme} onToggleTheme={toggle} />}
      {/* stays mounted so the conversation survives a visit to home */}
      <Chat hidden={!chat} theme={theme} onToggleTheme={toggle} />
    </>
  )
}
