export const eventActions = [
  'Create event',
  'View events',
  'Search events',
  'Update event',
  'Delete event',
  'Book tickets',
  'Add seats',
  'My bookings',
  'Cancel booking',
] as const

export type Action = (typeof eventActions)[number] | 'Register now' | 'Sign in'
