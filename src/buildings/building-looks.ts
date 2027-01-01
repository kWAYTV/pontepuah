import type { BuildingStyle } from '../../city-format/city.ts'
import { pick, seededRandom } from '../geometry/random.ts'

export type Color = readonly [red: number, green: number, blue: number]

interface Look {
  /** Metres between windows. */
  bay: number
  /** For buildings nobody has photographed. */
  walls: readonly Color[]
}

export const LOOKS: Record<BuildingStyle, Look> = {
  granite: {
    bay: 2.6,
    walls: [[168, 158, 140], [156, 148, 133], [178, 166, 145], [214, 205, 186], [186, 176, 158]],
  },
  house: {
    bay: 3.4,
    walls: [[232, 226, 212], [219, 203, 172], [201, 207, 205], [226, 212, 190], [170, 161, 146], [205, 178, 148]],
  },
  render: {
    bay: 3,
    walls: [[222, 214, 196], [205, 194, 172], [230, 227, 218], [196, 184, 166], [214, 200, 178]],
  },
  brick: {
    bay: 3,
    walls: [[158, 98, 74], [142, 88, 68], [172, 116, 86], [126, 84, 68]],
  },
  modern: {
    bay: 3.6,
    walls: [[226, 224, 218], [186, 182, 174], [148, 144, 138], [206, 196, 180], [238, 236, 230]],
  },
  office: {
    bay: 2.4,
    walls: [[190, 186, 176], [172, 168, 160], [212, 208, 198]],
  },
  industrial: {
    bay: 5,
    walls: [[186, 188, 186], [160, 170, 176], [202, 198, 188], [150, 158, 150]],
  },
}

export function wallColor(style: BuildingStyle, seed: number): Color {
  const [red, green, blue] = pick(LOOKS[style].walls, seededRandom(seed))
  const shade = 0.94 + seededRandom(seed, 1) * 0.1
  return [Math.min(red * shade, 255), Math.min(green * shade, 255), Math.min(blue * shade, 255)]
}

/** Reads colors such as `#c89b77`. */
export function colorOf(hex: string): Color {
  const [red, green, blue] = [1, 3, 5].map((start) => Number.parseInt(hex.slice(start, start + 2), 16))
  return [red, green, blue]
}
