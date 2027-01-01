import { UNITS_PER_METRE } from '../../city-format/area.ts'
import type { ShopfrontRecord } from '../../city-format/city.ts'
import { seededRandom } from '../geometry/random.ts'
import { type HeightPatch, heightInPatch } from '../ground/height-patch.ts'
import { TRADES } from './interiors/shop-interiors.js'
import { TRADE_LOOKS } from './trade-looks.ts'

/** A shopfront, measured from the tile's corner. */
export interface Shop {
  name: string
  x: number
  y: number
  z: number
  /** Points out of the shop. */
  normal: [x: number, z: number]
  width: number
  seed: number
  interior: number
  background: string
  letters: string
  isClub: boolean
  awning?: string
}

const AWNINGS = ['#7c2327', '#1f4a3a', '#e6dfcd', '#24364f', '#b9793a']

function numberOf(name: string): number {
  return [...name].reduce((sum, letter) => (sum * 31 + letter.codePointAt(0)!) % 9973, 7)
}

export function readShops(records: ShopfrontRecord[], heights: HeightPatch): Shop[] {
  return records.map((record) => {
    const x = record.x / UNITS_PER_METRE
    const z = record.z / UNITS_PER_METRE
    const heading = (record.heading * Math.PI) / 180
    const look = TRADE_LOOKS[record.trade]
    // By name, so that all the windows of one shop look alike.
    const luck = (n: number) => seededRandom(numberOf(record.name) + n * 7, record.name.length)
    const [background, letters] = look.signs[Math.floor(luck(1) * look.signs.length)]
    return {
      name: record.name,
      x,
      y: heightInPatch(heights, x, z),
      z,
      normal: [Math.cos(heading), Math.sin(heading)],
      width: record.width / UNITS_PER_METRE,
      seed: Math.floor(luck(2) * 255),
      interior: TRADES.indexOf(look.interior),
      background: record.background ?? background,
      letters: record.letters ?? letters,
      isClub: look.isClub ?? false,
      ...(luck(3) < (look.awning ?? 0) && { awning: AWNINGS[Math.floor(luck(4) * AWNINGS.length)] }),
    }
  })
}
