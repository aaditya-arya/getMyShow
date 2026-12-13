import { useState } from 'react'
import { eventActions } from '../actions'
import type { Action } from '../actions'
import { Sparkle } from './Sparkle'

export function EventHero({ onAction }: { onAction: (action: Action) => void }) {
  const [menuOpen, setMenuOpen] = useState(false)

  function selectAction(action: Action) {
    setMenuOpen(false)
    onAction(action)
  }

  return (
    <section className="experience-section" id="events" aria-labelledby="experience-title">
      <header className="event-header">
        <a className="small-wordmark" href="#welcome" aria-label="getMyShow home">getMyShow<span>.</span></a>
        <button
          className="menu-toggle" aria-expanded={menuOpen} aria-controls="event-actions"
          onClick={() => setMenuOpen(!menuOpen)}
        >
          {menuOpen ? 'Close menu' : 'Menu'} <span aria-hidden="true">{menuOpen ? '−' : '+'}</span>
        </button>
        <nav id="event-actions" className="event-navigation" data-open={menuOpen} aria-label="Event and booking actions">
          {eventActions.map(action => (
            <button key={action} onClick={() => selectAction(action)}>{action}</button>
          ))}
        </nav>
      </header>

      <div className="experience-hero">
        <div className="experience-copy">
          <p className="eyebrow"><span className="tiny-cross" aria-hidden="true">✳</span> MORE THAN JUST A TICKET</p>
          <h2 id="experience-title">CONNECT.<br />INSPIRE.<br />TRANSFORM.</h2>
          <p className="experience-caption">Be in the room. Be in the moment.</p>
        </div>

        <div className="stage-cutout">
          <div className="stage-cutout-inner">
            <img
              src="/images/stage-conference.png"
              alt="An on-stage conversation bringing people and ideas together"
              width="1536" height="1024" loading="lazy"
            />
          </div>
        </div>

        <div className="experience-invitation">
          <button className="ticket-burst" aria-label="Grab your ticket" onClick={() => onAction('Book tickets')}>
            <span className="burst-shape" aria-hidden="true" />
            <span className="burst-text">Grab<br />your<br />ticket</span>
          </button>
          <p>For the music lovers, the big thinkers, the loud cheerers.<br /><strong>There&apos;s a place for you here.</strong></p>
          <Sparkle className="invitation-sparkle" />
        </div>
      </div>

      <div className="stage-banner">
        <img
          src="/images/stage-concert.png"
          alt="An electric live concert with a crowd enjoying the performance"
          width="1536" height="1024" loading="lazy"
        />
        <div className="banner-caption"><span>LESS WATCHING.<br />MORE BEING THERE.</span><span>Find your kind of unforgettable.</span></div>
      </div>

      <footer className="site-footer">
        <a className="small-wordmark" href="#welcome">getMyShow<span>.</span></a>
        <p>Good people. Great moments.</p>
        <a className="back-to-top" href="#welcome">Back to the beginning</a>
      </footer>
    </section>
  )
}
