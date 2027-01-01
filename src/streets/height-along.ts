import type { Street } from './street.ts'
import { positionAt } from './walk-along.ts'

/** Height of a bridge's deck some metres from its start. Other streets have none. */
export function heightAlong({ path, deck }: Street, along: number): number | undefined {
  if (!deck) return undefined
  const { point, fraction } = positionAt(path, along)
  return deck[point] + (deck[point + 1] - deck[point]) * fraction
}
