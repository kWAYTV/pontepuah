import type { HorizonFile, LandFile, PlaceRecord, StreetRecord, StreetsFile } from '../../city-format/city.ts'
import { HALF_SIZE } from '../../city-format/area.ts'
import { toSteps } from '../../city-format/steps.ts'
import type { Crossing } from '../streets/crossings.ts'
import type { LandArea } from '../ground/land.ts'
import type { Pier } from '../bridges/piers.ts'
import type { RailGap } from '../bridges/rail-gaps.ts'
import type { Place } from '../shops/places.ts'
import type { Street } from '../streets/streets.ts'
import type { HeightGrid } from '../geography/height-grid.ts'
import type { Point } from '../geography/projection.ts'
import { encodePath, toUnits } from './encode.ts'

const HORIZON_STEP = 50

export function streetsFile(streets: Street[], bridges: Map<Street, Bridge>, crossings: Crossing[]): StreetsFile {
  const names = new Indexer<string>()
  const junctions = new Indexer<number>()
  return {
    streets: streets.map((street) => ({
      from: junctions.indexOf(street.from),
      to: junctions.indexOf(street.to),
      kind: street.kind,
      width: toUnits(street.width),
      name: street.name ? names.indexOf(street.name) : -1,
      ...(street.limit && { limit: street.limit }),
      ...(street.surface !== 'asphalt' && { surface: street.surface }),
      ...sidewalksOf(street),
      ...(street.oneway && { oneway: 1 as const }),
      ...(street.isRoundabout && { roundabout: 1 as const }),
      path: encodePath(street.points),
      ...bridgeOf(bridges.get(street)),
      ...(street.isEmbankment && { embankment: 1 as const }),
    })),
    crossings: crossings.flatMap(({ x, z, heading, width }) => [
      toUnits(x),
      toUnits(z),
      Math.round((heading * 180) / Math.PI),
      toUnits(width),
    ]),
    names: names.values,
  }
}

function sidewalksOf({ sidewalks }: Street): Pick<StreetRecord, 'sidewalks' | 'sidewalkSurface'> {
  if (!sidewalks) return {}
  const { left, right, surface } = sidewalks
  return { sidewalks: [toUnits(left), toUnits(right)], ...(surface !== 'tiles' && { sidewalkSurface: surface }) }
}

/** Everything about a bridge that is not in its street. */
export interface Bridge {
  deck: number[]
  piers: Pier[]
  railGaps: RailGap[]
}

function bridgeOf(bridge: Bridge | undefined): Pick<StreetRecord, 'deck' | 'piers' | 'railGaps'> {
  if (!bridge) return {}
  const piers = bridge.piers.flatMap(({ along, foot }) => [toUnits(along), toUnits(foot)])
  const railGaps = bridge.railGaps.flatMap(({ side, start, end }) => [side === 'left' ? 0 : 1, toUnits(start), toUnits(end)])
  return { deck: bridge.deck.map(toUnits), ...(piers.length > 0 && { piers }), ...(railGaps.length > 0 && { railGaps }) }
}

export function landFile(land: LandArea[], sea: Point[]): LandFile {
  return { areas: land.map(({ kind, ring, surface }) => ({ kind, ring: encodePath(ring), ...(surface && { surface }) })), sea: encodePath(sea) }
}

export function placesFile(places: Place[]): PlaceRecord[] {
  return places.map(({ name, kind, x, z }) => ({ name, kind, x: toUnits(x), z: toUnits(z) }))
}

export function horizonFile(terrain: HeightGrid): HorizonFile {
  const perSide = (HALF_SIZE * 2) / HORIZON_STEP + 1
  const heights: number[] = []
  for (let row = 0; row < perSide; row++) {
    for (let column = 0; column < perSide; column++) {
      heights.push(toUnits(terrain.at({ x: column * HORIZON_STEP - HALF_SIZE, z: row * HORIZON_STEP - HALF_SIZE })))
    }
  }
  return { perSide, heights: toSteps(heights, 1) }
}

class Indexer<T> {
  readonly values: T[] = []
  private readonly indexes = new Map<T, number>()

  indexOf(value: T): number {
    const known = this.indexes.get(value)
    if (known !== undefined) return known
    this.indexes.set(value, this.values.length)
    return this.values.push(value) - 1
  }
}
