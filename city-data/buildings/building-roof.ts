import { type Color, luminance, mix, saturate, toHex, typicalColor, withLuminance } from '../geography/color.ts'
import type { Point } from '../geography/projection.ts'
import { sampleInside } from '../geography/sample-inside.ts'
import type { PhotoLookup } from '../sources/aerial-photo.ts'

const SPACING = 0.8
/** Clean, dry clay. Dirt, moss and glare in the photo pull measured roofs towards gray. */
const CLAY: Color = [168, 92, 62]
/** Below this a roof was in shadow, and its color can't be trusted. */
const SHADOW = 55
const DARKEST = 78
const LIGHTEST = 150
const GRAVEL: Color = [138, 134, 126]
/** Roofs with less clay than this have a terrace or gravel. */
const TILED_SHARE = 0.33

/** The color of a roof from the air, and whether it has clay tiles. */
export function measureRoof(rings: Point[][], photoAt: PhotoLookup): { roof: string; tiled: boolean } {
  const colors = sampleInside(rings, SPACING).flatMap((point) => {
    const color = photoAt(point)
    return color ? [color] : []
  })
  const clay = colors.filter(isClay)
  const tiled = clay.length > colors.length * TILED_SHARE
  const seen = typicalColor(tiled ? clay : colors, 0.35, 0.85)
  const color = seen && (tiled || luminance(seen) > SHADOW) ? seen : GRAVEL
  const surface = tiled ? mix(color, CLAY, 0.5) : saturate(color, 0.5)
  const light = Math.min(Math.max(luminance(color) * 0.8, DARKEST), LIGHTEST)
  return { roof: toHex(withLuminance(surface, light)), tiled }
}

function isClay([red, green, blue]: Color): boolean {
  return red > 45 && red > blue * 1.2 && red > green * 1.1
}
