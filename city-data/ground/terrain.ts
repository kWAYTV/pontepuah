import { WATER_LEVEL } from '../../city-format/area.ts'
import { HeightGrid } from '../geography/height-grid.ts'
import { boundsOf, contains, distanceToRing } from '../geography/polygon.ts'
import type { Point } from '../geography/projection.ts'
import { fitStreets } from './fit-streets.ts'
import type { LandArea } from './land.ts'
import { levelStreets } from './street-levels.ts'
import type { StreetProfile } from '../streets/street-profile.ts'
import type { Street } from '../streets/streets.ts'

const RIVER_BED = WATER_LEVEL - 2.4
const LOWEST_GROUND = WATER_LEVEL + 0.6
const BANK_STEEPNESS = 0.9
/** Beyond this distance the shore no longer shapes the ground. */
const BANK_WIDTH = 12

/** Squares, car parks and courts are laid level, whatever stood on them when the survey was made. */
const LEVEL_LAND = new Set(['plaza', 'parking', 'pitch', 'playground', 'urban', 'garden'])
const AVERAGED = [6, 13]
const DIRECTIONS = 8

/** Works out the ground without streets once, and returns how to lay any set of streets on it. */
export function prepareGround(groundAt: (point: Point) => number, sea: Point[], land: LandArea[]) {
  const squares = land.filter(({ kind }) => LEVEL_LAND.has(kind)).map(({ ring }) => ({ ring, bounds: boundsOf(ring) }))
  const isLevel = (point: Point) =>
    squares.some(({ ring, bounds }) => isWithin(bounds, point) && contains(ring, point))
  const bare = new HeightGrid((point) => {
    const bank = distanceToRing(sea, point, BANK_WIDTH) * BANK_STEEPNESS
    const isSea = contains(sea, point)
    const shore = isSea ? Math.max(WATER_LEVEL - bank, RIVER_BED) : WATER_LEVEL + bank
    const natural = isLevel(point) ? average(groundAt, point) : groundAt(point)
    const ground = isSea ? shore : Math.max(natural, LOWEST_GROUND)
    return bank < BANK_WIDTH * BANK_STEEPNESS ? Math.min(ground, shore) : ground
  })
  return (profiles: Map<Street, StreetProfile>): HeightGrid => {
    const streetLevel = levelStreets(profiles)
    const terrain = new HeightGrid((point) => {
      const ground = bare.at(point)
      const street = streetLevel(point)
      // Streets along the water stand on a quay.
      return street ? ground + (Math.max(street.height, LOWEST_GROUND) - ground) * street.weight : ground
    })
    fitStreets(terrain, profiles, LOWEST_GROUND)
    return terrain
  }
}

function average(heightAt: (point: Point) => number, { x, z }: Point): number {
  let total = heightAt({ x, z })
  for (const radius of AVERAGED) {
    for (let i = 0; i < DIRECTIONS; i++) {
      const angle = (i / DIRECTIONS) * Math.PI * 2
      total += heightAt({ x: x + Math.cos(angle) * radius, z: z + Math.sin(angle) * radius })
    }
  }
  return total / (1 + AVERAGED.length * DIRECTIONS)
}

function isWithin({ minX, minZ, maxX, maxZ }: ReturnType<typeof boundsOf>, { x, z }: Point): boolean {
  return x >= minX && x <= maxX && z >= minZ && z <= maxZ
}
