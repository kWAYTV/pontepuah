import type { LandKind, SurfaceKind } from '../../city-format/city.ts'
import type { LandArea } from '../city/land.ts'
import { strokePath } from '../geometry/stroke-path.ts'
import type { Street } from '../streets/street.ts'

/** What the ground around homes, workshops and cars is laid with. */
export const YARDS: Partial<Record<LandKind, SurfaceKind>> = { urban: 'concrete', industrial: 'concrete', parking: 'asphalt' }

const YARD = '#0000ff'
const NOTHING = '#000'
/** Homes have hard ground this close to a street, and all around in the centre. Behind it there are gardens. */
const FORECOURT = 7
const CENTRE = 1100

/** Marks in blue where the ground is a yard. */
export function paintYards(context: OffscreenCanvasRenderingContext2D, land: LandArea[], streets: Street[]) {
  for (const { kind, path } of land) {
    if (kind === 'stream') continue
    context.fillStyle = YARDS[kind] && kind !== 'urban' ? YARD : NOTHING
    context.fill(path)
    if (kind === 'urban') paintForecourts(context, path, streets)
  }
}

function paintForecourts(context: OffscreenCanvasRenderingContext2D, homes: Path2D, streets: Street[]) {
  context.save()
  context.clip(homes)
  context.fillStyle = context.strokeStyle = YARD
  context.beginPath()
  context.arc(0, 0, CENTRE, 0, Math.PI * 2)
  context.fill()
  for (const { path, width } of streets) strokePath(context, path, width + FORECOURT * 2)
  context.restore()
}
