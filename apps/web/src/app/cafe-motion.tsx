import { useEffect, useRef, useState } from 'react'
import { Icon } from '@easy-viet/ui/controls'

const clips = [
  { src: '/scenes/cafe-v1/hello.mp4', label: 'Wave hello' },
  { src: '/scenes/cafe-v1/offer.mp4', label: 'Offer coffee' },
]

// A silent illustration. No playback event can submit or advance the lesson.
export function CafeMotion() {
  const player = useRef<HTMLVideoElement>(null)
  const [active, setActive] = useState('')
  const [failed, setFailed] = useState(false)

  useEffect(() => {
    const video = player.current!
    function hide() {
      if (document.hidden) video.pause()
    }
    document.addEventListener('visibilitychange', hide)
    return () => {
      document.removeEventListener('visibilitychange', hide)
      video.pause()
      video.removeAttribute('src')
      video.load()
    }
  }, [])

  function fallback(video: HTMLVideoElement) {
    if (!video.hasAttribute('src')) return
    video.removeAttribute('src')
    video.load()
    setActive('')
    setFailed(true)
  }

  function toggle(src: string) {
    const video = player.current!
    if (video.getAttribute('src') !== src) video.src = src
    else if (!video.paused) {
      video.pause()
      return
    }
    setFailed(false)
    void video.play().catch((error) => {
      if (error.name !== 'AbortError' && video.getAttribute('src') === src) fallback(video)
    })
  }

  return (
    <section className="cafe-motion" aria-label="Café scene">
      <video
        ref={player}
        width="720"
        height="432"
        poster="/scenes/cafe-v1/poster.webp"
        preload="none"
        playsInline
        muted
        aria-label="Alex and Cô Lan wave to each other. Cô Lan offers Alex a coffee."
        onPlay={(e) => setActive(e.currentTarget.getAttribute('src') ?? '')}
        onPause={(e) => {
          if (e.currentTarget.paused) setActive('')
        }}
        onError={(e) => fallback(e.currentTarget)}
      />
      {clips.map(({ src, label }) => (
        <button
          key={src}
          type="button"
          aria-label={active === src ? 'Pause ' + label : label}
          data-playing={active === src}
          onClick={() => toggle(src)}
        >
          {active === src ? <span aria-hidden="true" /> : <Icon name="play" />}
          {label}
        </button>
      ))}
      {failed && <small role="status">Video unavailable. You can still read the dialogue.</small>}
    </section>
  )
}
