import { TILE_SIZE } from '../../city-format/area.ts'
import type { LandArea } from '../city/land.ts'
import { LAND_COLORS, OPEN_GROUND } from './land-colors.ts'

const PIXELS = 256
const STREAM_WIDTH = 2.5

/** Paints what the ground is made of: grass, woods, yards, sand. */
export function paintLand(areas: LandArea[], left: number, top: number): ImageBitmap {
  const canvas = new OffscreenCanvas(PIXELS, PIXELS)
  const context = canvas.getContext('2d')!
  context.fillStyle = OPEN_GROUND
  context.fillRect(0, 0, PIXELS, PIXELS)
  context.scale(PIXELS / TILE_SIZE, PIXELS / TILE_SIZE)
  context.translate(-left, -top)
  context.lineWidth = STREAM_WIDTH
  for (const { kind, path } of areas) {
    context.fillStyle = context.strokeStyle = LAND_COLORS[kind]
    if (kind === 'stream') context.stroke(path)
    else context.fill(path)
  }
  return canvas.transferToImageBitmap()
}
