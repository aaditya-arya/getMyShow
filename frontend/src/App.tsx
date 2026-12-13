import { useState } from 'react'
import type { Action } from './actions'
import { ActionDialog } from './components/ActionDialog'
import { EntryPage } from './components/EntryPage'
import { EventHero } from './components/EventHero'

function App() {
  const [action, setAction] = useState<Action | null>(null)

  return (
    <>
      <a className="skip-link" href="#events">Skip to events</a>
      <main>
        <EntryPage onAction={setAction} />
        <EventHero onAction={setAction} />
      </main>
      <ActionDialog action={action} onClose={() => setAction(null)} />
    </>
  )
}

export default App
