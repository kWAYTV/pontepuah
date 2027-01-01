import type { LandArea } from '../ground/land.ts'
import { contains } from '../geography/polygon.ts'
import type { Point } from '../geography/projection.ts'
import type { Shopfront } from '../shops/shopfronts.ts'
import type { NearbyStreets } from '../streets/nearby-streets.ts'
import type { FurniturePiece } from './surveyed-furniture.ts'

const SERVING = new Set<Shopfront['trade']>(['bar', 'cafe', 'restaurant'])
const FROM_WALL = [2.1, 4.3]
const APART = 2.3
/** Enough for a car to get past the tables. */
const FREE_LANE = 2.6

/** Tables outside the bars that open on a square or a wide pedestrian street, and the crosses of the pharmacies. */
export function furnishShopfronts(shopfronts: Shopfront[], land: LandArea[], streets: NearbyStreets, isTaken: (point: Point) => boolean): FurniturePiece[] {
  const squares = land.filter(({ kind }) => kind === 'plaza')
  const placed: Point[] = []
  return shopfronts.flatMap((shopfront): FurniturePiece[] => {
    const { x, z, heading, width, trade } = shopfront
    if (trade === 'pharmacy') return [{ kind: 'pharmacy-cross', x, z, heading }]
    if (!SERVING.has(trade)) return []
    const pieces: FurniturePiece[] = []
    for (const out of FROM_WALL) {
      for (const aside of [-width / 4 - APART / 4, width / 4 + APART / 4]) {
        const place = {
          x: x + Math.cos(heading) * out - Math.sin(heading) * aside,
          z: z + Math.sin(heading) * out + Math.cos(heading) * aside,
        }
        const street = streets.nearest(place)
        const isOutside = squares.some(({ ring }) => contains(ring, place)) || street?.street.kind === 'pedestrian'
        const blocksStreet = street !== undefined && street.fromMiddle < FREE_LANE
        const isCrowded = placed.some((other) => Math.hypot(other.x - place.x, other.z - place.z) < APART * 0.9)
        if (!isOutside || blocksStreet || isCrowded || isTaken(place)) continue
        placed.push(place)
        pieces.push({ kind: 'cafe-table', ...place, heading: heading + aside })
        if (out > 3) pieces.push({ kind: 'parasol', ...place, heading })
      }
    }
    return pieces
  })
}
