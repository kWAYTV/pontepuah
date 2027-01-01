import type { BuildingRecord, FloorKind, WallMaterial } from '../../city-format/city.ts'
import { seededRandom } from '../geometry/random.ts'
import { type Color, colorOf, LOOKS } from './building-looks.ts'

export interface FacadePlan {
  material: WallMaterial | 'metal'
  frame: Color
  /** Metres between windows. */
  bay: number
  /** Windows across the widest front, where known. */
  bays?: number
  floors: FloorKind[]
  top: 'eaves' | 'cornice' | 'balustrade' | 'setback'
}

const FRAMES: Color[] = [[240, 240, 236], [240, 240, 236], [236, 232, 220], [70, 46, 32], [44, 58, 50], [50, 52, 56], [120, 78, 48]]

/** How a building's facade is arranged: as described from its photo, or in the way of its age and use. */
export function planFacade(record: BuildingRecord, seed: number): FacadePlan {
  const { bay } = LOOKS[record.style]
  if (!record.facade) return { ...guess(record, seed), bay }
  const { material, frame, bays, floors, top } = record.facade
  return { material, frame: colorOf(frame), bay, bays, floors: fit(floors, record.floors), top }
}

/** The survey's floors win, because attics and basements are easy to miss in a photo. */
function fit(seen: FloorKind[], count: number): FloorKind[] {
  if (seen.length === count) return seen
  const typical = seen[Math.min(1, seen.length - 1)]
  return Array.from({ length: count }, (_, i) => seen[i] ?? typical)
}

function guess({ style, floors: count, tiled }: BuildingRecord, seed: number): Omit<FacadePlan, 'bay'> {
  const luck = (n: number) => seededRandom(seed, n)
  const frame = FRAMES[Math.floor(luck(1) * FRAMES.length)]
  const top = tiled ? 'eaves' : 'cornice'
  const ground: FloorKind = luck(2) < (count > 3 ? 0.6 : count === 3 ? 0.3 : 0) ? 'shop' : count < 3 || luck(2) < 0.85 ? 'doors' : 'garage'
  const stack = (upper: (floor: number) => FloorKind, first: FloorKind = ground) =>
    Array.from({ length: count }, (_, floor) => (floor === 0 ? first : upper(floor)))

  switch (style) {
    case 'granite': {
      const main: FloorKind = luck(3) < 0.35 ? 'long-balcony' : luck(3) < 0.75 ? 'balconies' : 'tall-windows'
      const last: FloorKind = luck(4) < 0.4 ? 'gallery' : 'windows'
      return { material: 'granite', frame, top, floors: stack((floor) => (floor === count - 1 && count > 2 ? last : main)) }
    }
    case 'house':
      return { material: 'plaster', frame, top, floors: stack(() => (luck(3) < 0.2 ? 'long-balcony' : 'windows')) }
    case 'render':
    case 'brick': {
      const kinds: FloorKind[] = ['windows', 'terrace', 'balconies', 'bay-gallery', 'gallery', 'windows', 'terrace']
      const kind = kinds[Math.floor(luck(3) * kinds.length)]
      const material = style === 'brick' ? 'brick' : luck(5) < 0.2 ? 'tile' : 'plaster'
      return { material, frame, top, floors: stack(() => kind) }
    }
    case 'modern':
      return {
        material: luck(5) < 0.6 ? 'panels' : 'brick',
        frame: [52, 55, 58],
        top: 'cornice',
        floors: stack(() => (luck(3) < 0.5 ? 'terrace' : luck(3) < 0.8 ? 'ribbon' : 'tall-windows')),
      }
    case 'office':
      return { material: 'panels', frame: [60, 63, 66], top: 'cornice', floors: stack(() => (luck(3) < 0.5 ? 'ribbon' : 'windows'), 'windows') }
    case 'industrial':
      return { material: 'metal', frame: [70, 74, 78], top: 'cornice', floors: stack(() => 'ribbon', 'garage') }
  }
}

export function shade(color: Color, amount: number): Color {
  return [color[0] * amount, color[1] * amount, color[2] * amount]
}
