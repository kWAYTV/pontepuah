import { TILE_SIZE } from '../../city-format/area.ts'
import { besidePath } from '../geometry/beside-path.ts'
import { strokePath } from '../geometry/stroke-path.ts'
import type { LandArea } from '../city/land.ts'
import type { Crossing } from '../streets/crossings.ts'
import { paintMarkings } from '../streets/paint-markings.ts'
import { isShared, type Street } from '../streets/street.ts'
import { paintYards } from './paint-yards.ts'

/** Each colour channel says where something is: the roadway in red, where people walk in green, and paint or yards in blue. */
const WALKING = '#00ff00'
const NOT_WALKING = '#ff00ff'

/** Pavements go on under the walls beside them, which are never as straight as the street. */
const UNDER_WALLS = 1
/** Metres over which the roadway fades out, and in how many steps. The ground material puts the kerb halfway. */
const EDGE_WIDTH = 1.5
const EDGE_STEPS = 8
const UNDER_EDGE = 0.45

/** Draws where roadways, pavements, yards and markings are. What they are made of is in the surface plan. */
export function paintSurfaces(
  streets: Street[],
  land: LandArea[],
  crossings: Crossing[],
  left: number,
  top: number,
  pixels: number,
): ImageBitmap {
  const canvas = new OffscreenCanvas(pixels, pixels)
  const context = canvas.getContext('2d')!
  context.fillStyle = '#000'
  context.fillRect(0, 0, pixels, pixels)
  context.scale(pixels / TILE_SIZE, pixels / TILE_SIZE)
  context.translate(-left, -top)
  context.lineCap = context.lineJoin = 'round'

  const onGround = streets.filter(({ deck }) => !deck)
  paintYards(context, land, onGround)
  paintSquares(context, land)
  context.fillStyle = context.strokeStyle = WALKING
  for (const street of onGround) paintPavements(context, street)
  const roadways = onGround.filter((street) => !isShared(street))
  clearYards(context, roadways)
  paintRoadways(context, roadways)

  paintMarkings(context, roadways, crossings, TILE_SIZE / pixels)
  return canvas.transferToImageBitmap()
}

/** Squares are paved, except for the lawns and courts inside them. */
function paintSquares(context: OffscreenCanvasRenderingContext2D, land: LandArea[]) {
  for (const { kind, path } of land) {
    if (kind === 'stream') continue
    context.globalCompositeOperation = kind === 'plaza' ? 'lighten' : 'multiply'
    context.fillStyle = kind === 'plaza' ? WALKING : NOT_WALKING
    context.fill(path)
  }
  context.globalCompositeOperation = 'source-over'
}

function paintPavements(context: OffscreenCanvasRenderingContext2D, street: Street) {
  const { path, width, sidewalks } = street
  if (isShared(street)) strokePath(context, path, width)
  for (const [side, sidewalk] of [[-1, sidewalks.left], [1, sidewalks.right]]) {
    if (sidewalk === 0) continue
    const painted = sidewalk + UNDER_WALLS
    strokePath(context, besidePath(path, (side * (width + painted)) / 2), painted + 0.2)
  }
}

/** On the roadway blue stands for paint. Yards reach a little under its edge, so no grass shows in between. */
function clearYards(context: OffscreenCanvasRenderingContext2D, streets: Street[]) {
  context.globalCompositeOperation = 'multiply'
  context.strokeStyle = '#ffff00'
  for (const { path, width } of streets) strokePath(context, path, Math.max(width - UNDER_EDGE * 2, 0.1))
  context.globalCompositeOperation = 'source-over'
}

/** Fading edges let the ground material draw straight kerbs from a small texture. */
function paintRoadways(context: OffscreenCanvasRenderingContext2D, streets: Street[]) {
  context.globalCompositeOperation = 'lighten'
  for (let step = 1; step <= EDGE_STEPS; step++) {
    const strength = step / EDGE_STEPS
    context.strokeStyle = `rgb(${Math.round(strength * 255)} 0 0)`
    for (const { path, width } of streets) strokePath(context, path, width + (0.5 - strength) * 2 * EDGE_WIDTH)
  }
  context.globalCompositeOperation = 'source-over'
}
