import { Icon } from './Chat'
import ThemeButton from './ThemeButton'

export default function Home({ theme, onToggleTheme }) {
  return (
    <main className="home">
      <nav>
        <span className="brand"><span className="logo"><Icon name="logo" /></span>HR Assistant</span>
        <ThemeButton theme={theme} onToggle={onToggleTheme} />
      </nav>
      <section className="hero">
        <h1>HR answers for your whole team</h1>
        <p>Ask about company policies, check your leave balance or book a meeting with HR.</p>
        <p dir="rtl" lang="ar">اسأل بالعربي أو بالإنجليزي، كتابة أو بصوتك.</p>
        <a className="open-chat" href="#chat">Open chat</a>
      </section>
    </main>
  )
}
