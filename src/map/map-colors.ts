import type { LandKind, StreetKind } from '../../city-format/city.ts'

export const MAP_GROUND = '#ece7da'
export const MAP_WATER = '#a9c9d6'
export const MAP_ROUTE = '#8c1530'
export const MAP_INK = '#1d2430'

export const MAP_LAND: Partial<Record<LandKind, string>> = {
  grass: '#cfdcae',
  garden: '#c4d6a0',
  forest: '#b9cb9a',
  scrub: '#d3d8b2',
  farmland: '#dfe0bd',
  pitch: '#b5d3a2',
  cemetery: '#d5d8c4',
  marsh: '#c5d2bd',
  sand: '#efe3bd',
  water: MAP_WATER,
  plaza: '#e3d9c3',
  industrial: '#e0dbd0',
}

interface MapStreet {
  color: string
  /** Metres. */
  width: number
}

/** From the least to the most important, which is also the order they are drawn in. */
export const MAP_STREETS: Partial<Record<StreetKind, MapStreet>> = {
  track: { color: '#d3cab3', width: 2.5 },
  path: { color: '#d3cab3', width: 2 },
  footway: { color: '#d9cdb4', width: 3 },
  steps: { color: '#cdbfa2', width: 3 },
  cycleway: { color: '#d9cdb4', width: 3 },
  service: { color: '#fbf9f3', width: 5 },
  pedestrian: { color: '#f4d9a8', width: 8 },
  living: { color: '#f8e4bf', width: 8 },
  residential: { color: '#ffffff', width: 9 },
  tertiary: { color: '#ffffff', width: 11 },
  secondary: { color: '#ffe9a6', width: 12 },
  primary: { color: '#ffdc82', width: 13 },
  trunk: { color: '#f7c169', width: 14 },
  motorway: { color: '#f0a95c', width: 14 },
}
