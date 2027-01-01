import type { StreetKind } from '../../city-format/city.ts'
import type { LandArea } from '../city/land.ts'
import type { Route } from '../navigation/find-route.ts'
import type { Street } from '../streets/street.ts'
import { MAP_GROUND, MAP_LAND, MAP_ROUTE, MAP_STREETS, MAP_WATER } from './map-colors.ts'

/** Pixels of the thinnest and widest street line, whatever the zoom. */
const THINNEST = 0.6

/** Draws the city as a paper map, in world metres. */
export class MapPainter {
  private readonly land: LandArea[]
  private readonly sea: Path2D
  private readonly streets = new Map<StreetKind, Path2D>()

  constructor(land: LandArea[], sea: Path2D, streets: Street[]) {
    this.land = land.filter(({ kind }) => MAP_LAND[kind])
    this.sea = sea
    for (const { kind, path } of streets) {
      const lines = this.streets.get(kind) ?? new Path2D()
      lines.moveTo(path[0], path[1])
      for (let i = 2; i < path.length; i += 2) lines.lineTo(path[i], path[i + 1])
      this.streets.set(kind, lines)
    }
  }

  /** The canvas must already be transformed to world metres, `scale` pixels each. */
  paint(context: CanvasRenderingContext2D, scale: number, area: { x: number; z: number; width: number; height: number }) {
    context.fillStyle = MAP_GROUND
    context.fillRect(area.x, area.z, area.width, area.height)
    for (const { kind, path } of this.land) {
      context.fillStyle = MAP_LAND[kind]!
      context.fill(path)
    }
    context.fillStyle = MAP_WATER
    context.fill(this.sea)
    context.lineCap = context.lineJoin = 'round'
    for (const [kind, { color, width }] of Object.entries(MAP_STREETS)) {
      const lines = this.streets.get(kind as StreetKind)
      if (!lines) continue
      context.strokeStyle = color
      context.lineWidth = Math.max(width, THINNEST / scale)
      context.stroke(lines)
    }
  }
}

export function paintRoute(context: CanvasRenderingContext2D, route: Route, width: number) {
  if (route.length < 4) return
  context.strokeStyle = MAP_ROUTE
  context.lineWidth = width
  context.lineCap = context.lineJoin = 'round'
  context.beginPath()
  for (let i = 0; i < route.length; i += 2) context.lineTo(route[i], route[i + 1])
  context.stroke()
}

export function paintPlayer(context: CanvasRenderingContext2D, x: number, y: number, heading: number, size: number) {
  context.save()
  context.translate(x, y)
  context.rotate(heading)
  context.beginPath()
  context.moveTo(size, 0)
  context.lineTo(-size * 0.75, size * 0.7)
  context.lineTo(-size * 0.4, 0)
  context.lineTo(-size * 0.75, -size * 0.7)
  context.closePath()
  context.fillStyle = MAP_ROUTE
  context.strokeStyle = '#fff'
  context.lineWidth = size * 0.28
  context.stroke()
  context.fill()
  context.restore()
}
