import { Icon } from './Chat'

export default function ThemeButton({ theme, onToggle }) {
  const label = theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'
  return (
    <button type="button" className="round" aria-label={label} title={label} onClick={onToggle}>
      <Icon name={theme === 'dark' ? 'sun' : 'moon'} />
    </button>
  )
}
