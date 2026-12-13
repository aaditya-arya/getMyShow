import { fireEvent, render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import App from './App'

describe('entry page and event experience', () => {
  it('lets a visitor open registration and return to exploring without claiming an account exists', async () => {
    const user = userEvent.setup()
    render(<App />)

    await user.click(screen.getByRole('button', { name: 'Register now' }))

    const dialog = screen.getByRole('dialog', { name: 'Register now' })
    expect(within(dialog).getByText('Account registration will be available soon.')).toBeVisible()

    await user.click(within(dialog).getByRole('button', { name: 'Close dialog' }))
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Explore events' })).toHaveAttribute('href', '#events')
  })

  it('opens the sign-in panel independently from registration', async () => {
    const user = userEvent.setup()
    render(<App />)

    await user.click(screen.getByRole('button', { name: 'Sign in' }))

    const dialog = screen.getByRole('dialog', { name: 'Sign in' })
    expect(within(dialog).getByText('Account sign-in will be available soon.')).toBeVisible()
    expect(within(dialog).queryByText('Account registration will be available soon.')).not.toBeInTheDocument()
  })

  it('opens the corresponding panel for every assessment event and booking action', async () => {
    const user = userEvent.setup()
    render(<App />)

    const navigation = screen.getByRole('navigation', { name: 'Event and booking actions' })
    const actions = [
      'Create event', 'View events', 'Search events', 'Update event', 'Delete event',
      'Book tickets', 'Add seats', 'My bookings', 'Cancel booking',
    ]

    for (const action of actions) {
      await user.click(within(navigation).getByRole('button', { name: action }))
      const dialog = screen.getByRole('dialog', { name: action })
      expect(within(dialog).getByText('This option will be available soon.')).toBeVisible()
      await user.click(within(dialog).getByRole('button', { name: 'Close dialog' }))
      expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
    }
  })

  it('lets the animated ticket badge open the booking panel', async () => {
    const user = userEvent.setup()
    render(<App />)

    await user.click(screen.getByRole('button', { name: 'Grab your ticket' }))

    expect(screen.getByRole('dialog', { name: 'Book tickets' })).toBeVisible()
  })

  it('clears a cancelled dialog so another action can be opened', async () => {
    const user = userEvent.setup()
    render(<App />)
    await user.click(screen.getByRole('button', { name: 'Register now' }))

    fireEvent(screen.getByRole('dialog'), new Event('cancel', { bubbles: true, cancelable: true }))

    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Sign in' }))
    expect(screen.getByRole('dialog', { name: 'Sign in' })).toBeVisible()
  })
})
