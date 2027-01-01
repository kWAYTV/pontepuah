import { densify } from '../geography/densify.ts'
import type { HeightGrid } from '../geography/height-grid.ts'
import type { Point } from '../geography/projection.ts'
import type { StreetProfile } from '../streets/street-profile.ts'
import type { Street } from '../streets/streets.ts'

const SPACING = 1
/** Across the deck, as shares of half its width. */
const ACROSS = [-1, -0.5, 0, 0.5, 1]
const BELOW = 0.08

/** Keeps the ground from coming through the roads on bridges and walls, without touching what holds up the streets on the ground. */
export function digUnderDecks(decks: Map<Street, number[]>, profiles: Map<Street, StreetProfile>, terrain: HeightGrid) {
  const held = new Set([...profiles.values()].flatMap(({ points }) => points.flatMap((point) => terrain.cornersAround(point))))
  for (const [{ points, width }, deck] of decks) {
    for (let i = 1; i < points.length; i++) {
      const [a, b] = [points[i - 1], points[i]]
      const length = Math.hypot(b.x - a.x, b.z - a.z)
      if (length === 0) continue
      const aside = { x: (-(b.z - a.z) / length) * (width / 2), z: ((b.x - a.x) / length) * (width / 2) }
      for (const middle of densify([a, b], SPACING)) {
        const height = deck[i - 1] + ((deck[i] - deck[i - 1]) * Math.hypot(middle.x - a.x, middle.z - a.z)) / length - BELOW
        for (const share of ACROSS) dig({ x: middle.x + aside.x * share, z: middle.z + aside.z * share }, height)
      }
    }
  }

  function dig(point: Point, height: number) {
    if (terrain.at(point) <= height) return
    for (const corner of terrain.cornersAround(point)) if (!held.has(corner)) terrain.keepBetween(corner, -Infinity, height)
  }
}
