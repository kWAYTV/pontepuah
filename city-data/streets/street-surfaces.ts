import type { StreetKind, SurfaceKind } from '../../city-format/city.ts'
import type { Tags } from '../sources/openstreetmap.ts'

const SURFACES: Record<string, SurfaceKind> = {
  asphalt: 'asphalt',
  chipseal: 'asphalt',
  paved: 'asphalt',
  concrete: 'concrete',
  'concrete:plates': 'concrete',
  'concrete:lanes': 'concrete',
  paving_stones: 'slabs',
  sett: 'sett',
  cobblestone: 'sett',
  unhewn_cobblestone: 'sett',
  bricks: 'sett',
  gravel: 'gravel',
  fine_gravel: 'gravel',
  pebblestone: 'gravel',
  compacted: 'gravel',
  ground: 'earth',
  dirt: 'earth',
  earth: 'earth',
  grass: 'earth',
  sand: 'earth',
  unpaved: 'earth',
  rock: 'earth',
  wood: 'wood',
}

/** The usual one of each kind of street in the city, for the ones without a surface on the map. */
const USUAL: Partial<Record<StreetKind, SurfaceKind>> = {
  living: 'slabs',
  pedestrian: 'slabs',
  footway: 'tiles',
  steps: 'slabs',
  track: 'earth',
  path: 'earth',
}

export function surfaceOf(tags: Tags, kind: StreetKind): SurfaceKind {
  return SURFACES[tags.surface] ?? USUAL[kind] ?? 'asphalt'
}
