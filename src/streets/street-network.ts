import { SpatialGrid } from '../geometry/spatial-grid.ts'
import { heightAlong } from './height-along.ts'
import { STREET_RULES } from './street-rules.ts'
import type { Street } from './street.ts'

export interface StreetPosition {
  street: Street
  /** Closest point on the centre line. */
  x: number
  z: number
  /** Metres from the start of the street, and away from its centre line. */
  along: number
  distance: number
}

const CELL = 60

/** Every street of the city and how they connect. */
export class StreetNetwork {
  readonly streets: Street[]
  private readonly grid = new SpatialGrid<Street>(CELL)
  private readonly byJunction = new Map<number, Street[]>()

  constructor(streets: Street[]) {
    this.streets = streets
    for (const street of streets) {
      this.grid.add(street, street.bounds)
      for (const junction of new Set([street.from, street.to])) {
        const list = this.byJunction.get(junction)
        if (list) list.push(street)
        else this.byJunction.set(junction, [street])
      }
    }
  }

  at(junction: number): Street[] {
    return this.byJunction.get(junction) ?? []
  }

  near(x: number, z: number, radius: number): Set<Street> {
    return this.grid.near(x, z, radius)
  }

  nearest(x: number, z: number, radius: number, accepts: (street: Street) => boolean = () => true): StreetPosition | undefined {
    let best: StreetPosition | undefined
    for (const street of this.near(x, z, radius)) {
      if (!accepts(street)) continue
      const position = projectOnto(street, x, z)
      if (position.distance <= radius && position.distance < (best?.distance ?? Infinity)) best = position
    }
    return best
  }

  /** Height of the highest bridge under someone standing at `y`. */
  deckHeight(x: number, z: number, y: number): number | undefined {
    let highest: number | undefined
    for (const street of this.near(x, z, 1)) {
      if (!street.deck) continue
      const { along, distance } = projectOnto(street, x, z)
      if (distance > street.width / 2 + 0.4) continue
      const height = heightAlong(street, along)!
      if (height <= y && height > (highest ?? -Infinity)) highest = height
    }
    return highest
  }
}

export function allowsCars(street: Street): boolean {
  return STREET_RULES[street.kind].cars
}

function projectOnto(street: Street, x: number, z: number): StreetPosition {
  const { path } = street
  const best = { street, x: 0, z: 0, along: 0, distance: Infinity }
  let walked = 0
  for (let i = 2; i < path.length; i += 2) {
    const [ax, az] = [path[i - 2], path[i - 1]]
    const dx = path[i] - ax
    const dz = path[i + 1] - az
    const length = Math.hypot(dx, dz)
    const t = length === 0 ? 0 : Math.min(Math.max(((x - ax) * dx + (z - az) * dz) / (length * length), 0), 1)
    const distance = Math.hypot(x - ax - dx * t, z - az - dz * t)
    if (distance < best.distance) Object.assign(best, { x: ax + dx * t, z: az + dz * t, along: walked + length * t, distance })
    walked += length
  }
  return best
}
