import { strokePath } from '../geometry/stroke-path.ts'
import type { Crossing } from './crossings.ts'
import type { Street } from './street.ts'

const LINE_WIDTH = 0.26
const JUNCTION_GAP = 7
const DASH = 2.5
const DASH_GAP = 3.5
const STRIPE = 0.5
const CROSSING_DEPTH = 3.2
/** Paint fades out over this many pixels, so the ground material can find its edge between them. It is at 0.66. */
const FADE_PIXELS = 2
const EDGE = 0.66
const STEPS = 16

/** Marks the paint on the roadways in blue, over whatever red and green are there. */
export function paintMarkings(context: OffscreenCanvasRenderingContext2D, streets: Street[], crossings: Crossing[], metresPerPixel: number) {
  const fade = FADE_PIXELS * metresPerPixel
  const lined = streets.filter(hasCentreLine)
  context.lineCap = 'butt'
  context.globalCompositeOperation = 'lighten'
  for (let step = 1; step <= STEPS; step++) {
    const beyond = (EDGE - step / STEPS) * fade
    context.strokeStyle = context.fillStyle = `rgb(0 0 ${Math.round((step / STEPS) * 255)})`
    if (LINE_WIDTH + beyond * 2 > 0) for (const street of lined) paintCentreLine(context, street, beyond)
    context.setLineDash([])
    if (STRIPE + beyond * 2 > 0) for (const crossing of crossings) paintCrossing(context, crossing, beyond)
  }
  context.globalCompositeOperation = 'source-over'
}

function hasCentreLine({ kind, width, oneway, length }: Street): boolean {
  const isWide = oneway ? width >= 6.4 : width >= 5.5
  return isWide && kind !== 'service' && length > JUNCTION_GAP * 2 + DASH
}

/** Dashes start and end short of junctions. */
function paintCentreLine(context: OffscreenCanvasRenderingContext2D, { path, length }: Street, beyond: number) {
  const along = Math.min(beyond, DASH_GAP / 2 - 0.1)
  const dashes: number[] = [0, JUNCTION_GAP - along]
  for (let painted = JUNCTION_GAP; painted + DASH < length - JUNCTION_GAP; painted += DASH + DASH_GAP) {
    dashes.push(DASH + along * 2, DASH_GAP - along * 2)
  }
  dashes[dashes.length - 1] += length
  context.setLineDash(dashes)
  strokePath(context, path, LINE_WIDTH + beyond * 2)
}

function paintCrossing(context: OffscreenCanvasRenderingContext2D, { x, z, heading, width }: Crossing, beyond: number) {
  context.save()
  context.translate(x, z)
  context.rotate(heading)
  const depth = CROSSING_DEPTH + beyond * 2
  for (let across = -width / 2 + 0.3; across < width / 2 - STRIPE; across += STRIPE * 2) {
    context.fillRect(-depth / 2, across - beyond, depth, STRIPE + beyond * 2)
  }
  context.restore()
}
