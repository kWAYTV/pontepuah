import type { LandKind } from '../../city-format/city.ts'

export const OPEN_GROUND = '#71804f'

export const LAND_COLORS: Record<LandKind, string> = {
  /** The gardens behind homes. What is paved is in the surface plan. */
  urban: '#6a7644',
  industrial: '#93908a',
  plaza: '#b3aa9a',
  parking: '#6f6f6e',
  grass: '#66793f',
  garden: '#5d7539',
  forest: '#4c5c31',
  scrub: '#78824a',
  farmland: '#8c9050',
  pitch: '#4d7a45',
  playground: '#a9785a',
  cemetery: '#97977f',
  sand: '#cdbd92',
  marsh: '#6f7550',
  water: '#3d5f63',
  stream: '#45666a',
}
