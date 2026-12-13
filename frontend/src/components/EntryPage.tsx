import type { Action } from '../actions'
import { Sparkle } from './Sparkle'

export function EntryPage({ onAction }: { onAction: (action: Action) => void }) {
  return (
    <section className="entry-page" id="welcome" aria-label="Welcome to getMyShow">
      <h1 className="entry-wordmark">getMyShow</h1>

      <div className="entry-utility">
        <p>LESS SCROLLING. MORE LIVING.</p>
        <button className="sign-in-button" onClick={() => onAction('Sign in')}>
          Sign in <span className="sign-in-dot" aria-hidden="true" />
        </button>
      </div>

      <div className="entry-grid">
        <div className="entry-copy">
          <div className="eyebrow"><Sparkle /> GOOD TIMES START HERE</div>
          <h2>Join events.<br />Meet your people.</h2>
          <p className="entry-description">
            Front-row feelings. New connections. Stories worth telling.
            Find a moment that feels like you.
          </p>
          <div className="entry-buttons">
            <button className="primary-button" onClick={() => onAction('Register now')}>
              Register now
            </button>
            <a className="outline-button" href="#events">Explore events</a>
          </div>
          <p className="entry-footnote">A little connection. A lot to remember.</p>
        </div>

        <div className="entry-art">
          <div className="orbit" aria-hidden="true" />
          <Sparkle className="art-sparkle sparkle-one" />
          <Sparkle className="art-sparkle sparkle-two" />
          <Sparkle className="art-sparkle sparkle-three" />
          <Sparkle className="art-sparkle sparkle-four" />

          <figure className="concert-ticket">
            <img
              src="/images/stage-concert.png"
              alt="A singer and live band performing under purple stage lights"
              width="1536" height="1024" fetchPriority="high"
            />
            <figcaption>
              <span className="ticket-label">FOR THE LOVE OF LIVE</span>
              <h3>Some nights<br />stay with you.</h3>
              <div className="ticket-bottom"><span>Music. People. Magic.</span><Sparkle /></div>
            </figcaption>
          </figure>

          <figure className="conversation-ticket">
            <img
              src="/images/stage-conference.png"
              alt="A speaker sharing ideas with an audience from a warmly lit stage"
              width="1536" height="1024"
            />
            <figcaption>
              <span className="ticket-label">GOOD COMPANY</span>
              <p>Big ideas.<br />Even better company.</p>
            </figcaption>
          </figure>

          <div className="purple-ticket">
            <Sparkle />
            <div><strong>Go where the good times are.</strong><span>Your next great story starts here.</span></div>
            <span className="ticket-perforation" aria-hidden="true" />
          </div>
        </div>
      </div>

      <a className="entry-discover" href="#events">
        <span className="scroll-line" aria-hidden="true" />
        THERE&apos;S A WHOLE WORLD OUT THERE
      </a>
    </section>
  )
}
