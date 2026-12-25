import { useEffect, useRef, useState } from 'react'

import ThemeButton from './ThemeButton'

export const ICONS = {
  back: 'M15 5l-7 7 7 7',
  sun: 'M12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5L19 19M5 19l1.5-1.5M17.5 6.5L19 5',
  moon: 'M20 14.5A8.5 8.5 0 0 1 9.5 4 8.5 8.5 0 1 0 20 14.5z',
  logo: 'M7 7h10v10H7zM10 10h4v4h-4zM9 3v4M15 3v4M9 17v4M15 17v4M3 9h4M3 15h4M17 9h4M17 15h4',
  send: 'M4 12l16-8-6 16-3-7z',
  mic: 'M12 3a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3zM5 11a7 7 0 0 0 14 0M12 18v3',
  stop: 'M7 7h10v10H7z',
  user: 'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4 21a8 8 0 0 1 16 0',
  file: 'M6 3h9l4 4v14H6zM14 3v5h5',
}

export const Icon = ({ name }) => (
  <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor"
    strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d={ICONS[name]} />
  </svg>
)

const SUGGESTIONS = [
  'كم يوم إجازة سنوية؟',
  'فاضلي كام يوم؟',
  'What is the training budget?',
  'Book a meeting with HR',
]

// keep the answer clean: drop the retrieved list and the [1] markers
function parse(reply) {
  const [body, list = ''] = reply.split('Retrieved:')
  const cited = new Set(body.match(/\[\d+\]/g) ?? [])
  const sources = list
    .split('\n')
    .map((line) => line.trim())
    .filter((line) => cited.has(line.split(' ')[0]))
    .map((line) => line.slice(line.indexOf(' ') + 1).replace(/\.(md|txt|pdf|docx)/, '').replaceAll('_', ' '))
  return { content: body.replace(/\s*\[\d+\]/g, '').trim(), sources: [...new Set(sources)] }
}

function speak(text) {
  const speech = new SpeechSynthesisUtterance(text)
  speech.lang = /[\u0600-\u06FF]/.test(text) ? 'ar-EG' : 'en-US'
  window.speechSynthesis.cancel()
  window.speechSynthesis.speak(speech)
}

export default function Chat({ hidden, theme, onToggleTheme }) {
  const [history, setHistory] = useState([])
  const [text, setText] = useState('')
  const [pending, setPending] = useState(null)
  const [loading, setLoading] = useState(false)

  const [recording, setRecording] = useState(false)
  const recorder = useRef(null)
  const thread = useRef(crypto.randomUUID()) // one conversation per page load

  const end = useRef(null)
  const add = (role, content, sources = []) =>
    setHistory((old) => [...old, { role, content, sources }])

  useEffect(() => {
    end.current?.scrollIntoView({ behavior: 'smooth' })
  }, [history, loading, pending, hidden])

  async function call(path, body) {
    setLoading(true)
    setPending(null)
    try {
      const response = await fetch(`/api${path}`, {
        method: 'POST',
        ...(body instanceof FormData
          ? { body }
          : {
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify(body),
            }),
      })
      if (!response.ok) throw new Error(`Error ${response.status}`)
      const data = await response.json()
      if (data.transcript) add('user', data.transcript)
      const answer = parse(data.reply)
      add('assistant', answer.content, answer.sources)
      if (data.transcript) speak(answer.content)
      if (data.needs_confirmation) setPending(data.thread_id)
    } catch (error) {
      add('assistant', `Request failed: ${error.message}`)
    } finally {
      setLoading(false)
    }
  }

  async function toggleRecording() {
    if (recording) {
      recorder.current.stop()
      setRecording(false)
      return
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      const chunks = []
      recorder.current = new MediaRecorder(stream)
      recorder.current.ondataavailable = (e) => chunks.push(e.data)
      recorder.current.onstop = () => {
        stream.getTracks().forEach((track) => track.stop())
        const form = new FormData()
        form.append('file', new Blob(chunks), 'question.webm')
        form.append('thread_id', thread.current)
        call('/voice', form)
      }
      recorder.current.start()
      setRecording(true)
    } catch (error) {
      add('assistant', `Microphone error: ${error.message}`)
    }
  }

  function send(event, suggestion) {
    event?.preventDefault()
    const message = (suggestion ?? text).trim()
    if (message.length < 3 || loading) return
    add('user', message)
    setText('')
    call('/chat', { message, thread_id: thread.current })
  }

  return (
      <main className="app" hidden={hidden}>
      <header>
        <a className="round back" href="#" aria-label="Back to home"><Icon name="back" /></a>
        <span className="logo"><Icon name="logo" /></span>
        <div>
          <h1>HR Assistant</h1>
          <p>AI agent · Policies, leave and meetings</p>
        </div>
        <ThemeButton theme={theme} onToggle={onToggleTheme} />
      </header>

      <section className="chat">
        {history.length === 0 && (
          <div className="welcome">
            <h2>أهلاً، أقدر أساعدك في إيه؟</h2>
            <div className="chips">
              {SUGGESTIONS.map((s) => (
                <button key={s} dir="auto" onClick={() => send(null, s)}>{s}</button>
              ))}
            </div>
          </div>
        )}
        {history.map((item, i) => (
          <div key={i} className={`row ${item.role}`}>
            <span className="avatar"><Icon name={item.role === 'user' ? 'user' : 'logo'} /></span>
            <div className="bubble" dir="auto">
              {item.content}
              {item.sources.map((source) => (
                <span key={source} className="source" dir="ltr"><Icon name="file" />{source}</span>
              ))}
            </div>
          </div>
        ))}
        {loading && <div className="typing" aria-label="Thinking"><i /><i /><i /></div>}
        {pending && (
          <div className="actions">
            <button className="primary" onClick={() => call('/confirm', { thread_id: pending, decision: 'yes' })}>
              تأكيد · Confirm
            </button>
            <button onClick={() => call('/confirm', { thread_id: pending, decision: 'no' })}>
              إلغاء · Cancel
            </button>
          </div>
        )}
        <div ref={end} />
      </section>

      <form onSubmit={send}>
        <button type="button" className={`round ${recording ? 'recording' : ''}`}
          onClick={toggleRecording} disabled={loading} aria-label={recording ? 'Stop' : 'Speak'}>
          <Icon name={recording ? 'stop' : 'mic'} />
        </button>
        <input dir="auto" value={text} onChange={(e) => setText(e.target.value)}
          placeholder="اكتب سؤالك… / Ask a question" />
        <button className="round primary" disabled={loading} aria-label="Send">
          <Icon name="send" />
        </button>
      </form>
      </main>
  )
}