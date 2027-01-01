import type { StreetKind } from '../../city-format/city.ts'
import type { Tags } from '../sources/openstreetmap.ts'

interface StreetClass {
  kind: StreetKind
  /** Metres. */
  width: number
}

const LANE_WIDTH = 3.2

const CLASSES: Record<string, StreetClass> = {
  motorway: { kind: 'motorway', width: 8 },
  motorway_link: { kind: 'motorway', width: 5 },
  trunk: { kind: 'trunk', width: 7.5 },
  trunk_link: { kind: 'trunk', width: 5 },
  primary: { kind: 'primary', width: 7.5 },
  primary_link: { kind: 'primary', width: 5 },
  secondary: { kind: 'secondary', width: 7 },
  secondary_link: { kind: 'secondary', width: 5 },
  tertiary: { kind: 'tertiary', width: 6.5 },
  tertiary_link: { kind: 'tertiary', width: 5 },
  residential: { kind: 'residential', width: 5.5 },
  unclassified: { kind: 'residential', width: 5.5 },
  living_street: { kind: 'living', width: 5 },
  service: { kind: 'service', width: 4 },
  pedestrian: { kind: 'pedestrian', width: 5 },
  footway: { kind: 'footway', width: 2.4 },
  cycleway: { kind: 'cycleway', width: 2.4 },
  track: { kind: 'track', width: 3 },
  path: { kind: 'path', width: 1.6 },
  steps: { kind: 'steps', width: 2.4 },
}

const ONE_LANE_KINDS = new Set<StreetKind>(['residential', 'service', 'living'])

export function classify(tags: Tags): StreetClass | undefined {
  const base = CLASSES[tags.highway]
  if (!base || tags.area === 'yes') return undefined
  return { kind: base.kind, width: widthOf(tags, base) }
}

export function isOneway(tags: Tags): boolean {
  return ['yes', '1', 'true'].includes(tags.oneway) || isRoundabout(tags) || tags.highway === 'motorway'
}

export function isRoundabout({ junction }: Tags): boolean {
  return junction === 'roundabout' || junction === 'circular'
}

function widthOf(tags: Tags, { kind, width }: StreetClass): number {
  const measured = Number.parseFloat(tags.width)
  if (measured >= 1 && measured <= 30) return measured
  const lanes = Number(tags.lanes)
  if (lanes >= 1 && lanes <= 6) return Math.max(lanes * LANE_WIDTH, 3.5)
  return isOneway(tags) && ONE_LANE_KINDS.has(kind) ? 4 : width
}
