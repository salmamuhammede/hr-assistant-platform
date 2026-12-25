import { useEffect, useRef } from 'react'

// animated background: a team of people connected to each other
export default function Network({ theme }) {
  const ref = useRef(null)

  useEffect(() => {
    const canvas = ref.current
    const ctx = canvas.getContext('2d')
    const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    const color = theme === 'dark' ? '61, 139, 255' : '11, 87, 208'
    let nodes = []
    let frame

    function draw() {
      const { width, height } = canvas
      ctx.clearRect(0, 0, width, height)
      nodes.forEach((a, i) => {
        if (!still) {
          a.x += a.dx
          a.y += a.dy
          if (a.x < 0 || a.x > width) a.dx *= -1
          if (a.y < 0 || a.y > height) a.dy *= -1
        }
        for (const b of nodes.slice(i + 1)) {
          const distance = Math.hypot(a.x - b.x, a.y - b.y)
          if (distance > 180) continue
          ctx.strokeStyle = `rgba(${color}, ${0.35 * (1 - distance / 180)})`
          ctx.beginPath()
          ctx.moveTo(a.x, a.y)
          ctx.lineTo(b.x, b.y)
          ctx.stroke()
        }
        // one person: a head above rounded shoulders
        ctx.fillStyle = `rgba(${color}, 0.7)`
        ctx.beginPath()
        ctx.arc(a.x, a.y - 4, 4, 0, Math.PI * 2)
        ctx.fill()
        ctx.beginPath()
        ctx.arc(a.x, a.y + 9, 8, Math.PI, 0)
        ctx.fill()
      })
      if (!still) frame = requestAnimationFrame(draw)
    }

    function resize() {
      cancelAnimationFrame(frame)
      canvas.width = window.innerWidth
      canvas.height = window.innerHeight
      const count = Math.min(60, Math.floor((canvas.width * canvas.height) / 22000))
      nodes = Array.from({ length: count }, () => ({
        x: Math.random() * canvas.width,
        y: Math.random() * canvas.height,
        dx: (Math.random() - 0.5) * 0.4,
        dy: (Math.random() - 0.5) * 0.4,
      }))
      draw()
    }

    resize()
    window.addEventListener('resize', resize)
    return () => {
      cancelAnimationFrame(frame)
      window.removeEventListener('resize', resize)
    }
  }, [theme])

  return <canvas ref={ref} className="network" aria-hidden="true" />
}
