import { UNITS_PER_METRE } from '../../city-format/area.ts'
import type { StreetKind, StreetsFile, SurfaceKind } from '../../city-format/city.ts'
import { decodePath, type Path, pathBounds, pathLength } from '../geometry/path.ts'
import type { Bounds } from '../geometry/spatial-grid.ts'
import { STREET_RULES } from './street-rules.ts'

export interface Street {
  from: number
  to: number
  kind: StreetKind
  width: number
  name: string
  oneway: boolean
  isRoundabout: boolean
  /** km/h. */
  speedLimit: number
  surface: SurfaceKind
  /** Metres of pavement on each side, which cars and people share in streets without kerbs. */
  sidewalks: { left: number; right: number }
  sidewalkSurface: SurfaceKind
  path: Path
  length: number
  bounds: Bounds
  /** Height of each point, for bridges. */
  deck?: Float32Array
  /** Whether the deck is the top of a retaining wall. */
  isEmbankment: boolean
  piers: { along: number; foot: number }[]
  /** Stretches of a bridge without railing. */
  railGaps: { side: -1 | 1; start: number; end: number }[]
}


const SHARED_KINDS = new Set<StreetKind>(['pedestrian', 'living', 'footway', 'cycleway', 'steps', 'path', 'track'])

export function decodeStreets({ names, streets }: StreetsFile): Street[] {
  return streets.map((record) => {
    const path = decodePath(record.path)
    const width = record.width / UNITS_PER_METRE
    const [left, right] = (record.sidewalks ?? [0, 0]).map((units) => units / UNITS_PER_METRE)
    return {
      from: record.from,
      to: record.to,
      kind: record.kind,
      width,
      name: names[record.name] ?? '',
      oneway: record.oneway === 1,
      isRoundabout: record.roundabout === 1,
      surface: record.surface ?? 'asphalt',
      sidewalks: { left, right },
      sidewalkSurface: record.sidewalkSurface ?? 'tiles',
      speedLimit: record.limit ?? STREET_RULES[record.kind].speedLimit,
      path,
      length: pathLength(path),
      bounds: pathBounds(path, width / 2 + Math.max(left, right) + 1),
      isEmbankment: record.embankment === 1,
      piers: decodePiers(record.piers ?? []),
      railGaps: decodeRailGaps(record.railGaps ?? []),
      ...(record.deck && { deck: Float32Array.from(record.deck, (height) => height / UNITS_PER_METRE) }),
    }
  })
}

function decodePiers(piers: number[]): Street['piers'] {
  return Array.from({ length: piers.length / 2 }, (_, i) => ({ along: piers[i * 2] / UNITS_PER_METRE, foot: piers[i * 2 + 1] / UNITS_PER_METRE }))
}

function decodeRailGaps(gaps: number[]): Street['railGaps'] {
  return Array.from({ length: gaps.length / 3 }, (_, i) => ({
    side: gaps[i * 3] === 0 ? -1 : 1,
    start: gaps[i * 3 + 1] / UNITS_PER_METRE,
    end: gaps[i * 3 + 2] / UNITS_PER_METRE,
  }))
}

/** Streets without a kerb, where everyone goes along the middle. */
export function isShared({ kind }: Street): boolean {
  return SHARED_KINDS.has(kind)
}
