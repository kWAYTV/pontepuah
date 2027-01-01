import { iconPath } from '../interface/icons.ts'
import type { JobKind } from './errand.ts'
import { JOB_ICONS } from './job-words.ts'

const PLATE = '#1c3f7c'
/** Icons are drawn on 24 units. This is how many of them the radius takes. */
const UNITS = 20

/** The same round sign in the street, on the map and on the minimap. */
export function paintJobSign(context: CanvasRenderingContext2D, kind: JobKind, x: number, y: number, radius: number) {
  context.save()
  context.translate(x, y)
  context.scale(radius / UNITS, radius / UNITS)
  context.beginPath()
  context.arc(0, 0, UNITS, 0, Math.PI * 2)
  context.fillStyle = '#fff'
  context.fill()
  context.beginPath()
  context.arc(0, 0, UNITS - 2.5, 0, Math.PI * 2)
  context.fillStyle = PLATE
  context.fill()
  context.translate(-12, -12)
  context.strokeStyle = '#fff'
  context.lineWidth = 2.2
  context.lineCap = context.lineJoin = 'round'
  context.stroke(iconPath(JOB_ICONS[kind]))
  context.restore()
}
