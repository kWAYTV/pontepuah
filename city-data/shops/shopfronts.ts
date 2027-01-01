import type { Trade } from '../../city-format/city.ts'
import { area, contains } from '../geography/polygon.ts'
import type { Point } from '../geography/projection.ts'
import type { Building } from '../buildings/buildings.ts'
import type { Shop } from './shops.ts'

/** A shop on the wall it opens in. */
export interface Shopfront extends Point {
  name: string
  trade: Trade
  /** The way it faces, in radians: 0 is east and a quarter turn is south. */
  heading: number
  width: number
  background?: string
  letters?: string
}

interface Space extends Point {
  heading: number
  width: number
}

const FARTHEST = 28
const TYPICAL_WIDTH = 5
const NARROWEST = 2.6
const FREE_IN_FRONT = [0.6, 1.4, 2.5]
const CELL = 30

/** Gives every shop the closest free stretch of wall that looks out on a street or a square, in its own building if it is known. */
export function placeShopfronts(shops: Shop[], buildings: Building[]): Shopfront[] {
  const cells = new Map<string, Building[]>()
  for (const building of buildings) {
    const key = cellOf(building.center)
    cells.set(key, [...(cells.get(key) ?? []), building])
  }
  const near = ({ x, z }: Point) =>
    [-2, -1, 0, 1, 2].flatMap((dx) => [-2, -1, 0, 1, 2].flatMap((dz) => cells.get(cellOf({ x: x + dx * CELL, z: z + dz * CELL })) ?? []))

  const spaces = new Map<Building, Space[]>()
  const spacesOf = (building: Building) => {
    const known = spaces.get(building)
    if (known) return known
    const around = near(building.center)
    const found = divideWalls(building).filter(({ x, z, heading }) => {
      const front = FREE_IN_FRONT.map((metres) => ({ x: x + Math.cos(heading) * metres, z: z + Math.sin(heading) * metres }))
      return !around.some(({ rings }) => front.some((point) => contains(rings[0], point)))
    })
    spaces.set(building, found)
    return found
  }

  const taken = new Set<Space>()
  const closest = (shop: Shop, among: Building[]) => {
    let best: { space: Space; building: Building; distance: number } | undefined
    for (const building of among) {
      // Standing inside a building is a strong hint, even when another one's wall is closer.
      const isHome = contains(building.rings[0], shop)
      for (const space of spacesOf(building)) {
        const distance = Math.hypot(space.x - shop.x, space.z - shop.z) - (isHome ? 12 : 0)
        if (!taken.has(space) && distance < (best?.distance ?? FARTHEST)) best = { space, building, distance }
      }
    }
    return best
  }
  return shops.toSorted((a, b) => certainty(b) - certainty(a)).flatMap((shop) => {
    const around = near(shop)
    const best = closest(shop, around.filter(({ reference }) => reference === shop.home)) ?? closest(shop, around)
    if (!best) return []
    const { reach = 0 } = shop
    const home = reach ? around.filter(({ reference }) => reference === best.building.reference) : [best.building]
    const all = home.flatMap(spacesOf).filter((space) => space === best.space || (!taken.has(space) && Math.hypot(space.x - shop.x, space.z - shop.z) < reach))
    return all.map((space) => {
      taken.add(space)
      return { ...shop, ...space }
    })
  })
}

/** Shops whose place is known choose their wall before the others. */
function certainty({ home, reach }: Shop): number {
  return reach ? 2 : home ? 1 : 0
}

/** A wall with a way through has no room for a shop. */
function divideWalls({ rings: [ring], passages = [] }: Building): Space[] {
  if (area(ring) < 15) return []
  const outward = signedArea(ring) > 0 ? 1 : -1
  return ring.flatMap((a, i) => {
    const b = ring[(i + 1) % ring.length]
    const length = Math.hypot(b.x - a.x, b.z - a.z)
    if (length < NARROWEST || passages.includes(i)) return []
    const count = Math.max(Math.round(length / TYPICAL_WIDTH), 1)
    const heading = Math.atan2(-(b.x - a.x) * outward, (b.z - a.z) * outward)
    return Array.from({ length: count }, (_, k) => ({
      x: a.x + ((b.x - a.x) * (k + 0.5)) / count,
      z: a.z + ((b.z - a.z) * (k + 0.5)) / count,
      heading,
      width: length / count,
    }))
  })
}

function signedArea(ring: Point[]): number {
  return ring.reduce((sum, a, i) => {
    const b = ring[(i + 1) % ring.length]
    return sum + a.x * b.z - b.x * a.z
  }, 0)
}

function cellOf({ x, z }: Point): string {
  return `${Math.floor(x / CELL)},${Math.floor(z / CELL)}`
}
