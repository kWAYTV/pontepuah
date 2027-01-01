import type { StreetKind } from '../../city-format/city.ts'
import type { Place } from '../places/place.ts'
import type { Street } from '../streets/street.ts'
import { positionAt } from '../streets/walk-along.ts'
import { MAP_INK } from './map-colors.ts'
import type { MapView } from './map-view.ts'

const PLACE_ZOOM = { landmark: 0.7, square: 1, culture: 1.3, sport: 1.3, park: 1.3, hotel: 3, service: 2.4, food: 2.4, shop: 3 }
const MAIN_STREETS = new Set<StreetKind>(['primary', 'secondary', 'trunk', 'motorway'])
const MAIN_STREET_ZOOM = 0.55
const STREET_ZOOM = 1.1
const FONT = 'Overpass, sans-serif'

/** Writes as many names as fit, the most important first. */
export function paintLabels(context: CanvasRenderingContext2D, view: MapView, streets: Street[], places: Place[]) {
  const taken: DOMRect[] = []
  const fits = (box: DOMRect) => {
    if (taken.some((other) => box.left < other.right && box.right > other.left && box.top < other.bottom && box.bottom > other.top)) {
      return false
    }
    taken.push(box)
    return true
  }
  context.textAlign = 'center'
  context.textBaseline = 'middle'
  context.lineJoin = 'round'
  context.strokeStyle = '#fffdf6'
  context.fillStyle = MAP_INK
  paintPlaceNames(context, view, places, fits)
  paintStreetNames(context, view, streets, fits)
}

function paintPlaceNames(context: CanvasRenderingContext2D, view: MapView, places: Place[], fits: (box: DOMRect) => boolean) {
  const { width, height } = context.canvas.getBoundingClientRect()
  context.font = `600 13px ${FONT}`
  context.lineWidth = 4
  const visible = places.filter(({ kind }) => view.scale >= PLACE_ZOOM[kind])
  for (const { name, x, z } of visible.sort((a, b) => PLACE_ZOOM[a.kind] - PLACE_ZOOM[b.kind])) {
    const point = view.toPixels(x, z)
    if (point.x < 0 || point.y < 0 || point.x > width || point.y > height) continue
    const textWidth = context.measureText(name).width
    if (!fits(new DOMRect(point.x - textWidth / 2 - 6, point.y - 9, textWidth + 12, 27))) continue
    context.beginPath()
    context.arc(point.x, point.y - 4, 3, 0, Math.PI * 2)
    context.fill()
    context.strokeText(name, point.x, point.y + 9)
    context.fillText(name, point.x, point.y + 9)
  }
}

function paintStreetNames(context: CanvasRenderingContext2D, view: MapView, streets: Street[], fits: (box: DOMRect) => boolean) {
  const { width, height } = context.canvas.getBoundingClientRect()
  const corner = view.toWorld(0, 0)
  const opposite = view.toWorld(width, height)
  const named = new Set<string>()
  context.font = `400 12px ${FONT}`
  context.lineWidth = 3
  const visible = streets.filter(({ name, kind, bounds }) => {
    const zoom = MAIN_STREETS.has(kind) ? MAIN_STREET_ZOOM : STREET_ZOOM
    const isInView = bounds.maxX > corner.x && bounds.minX < opposite.x && bounds.maxZ > corner.z && bounds.minZ < opposite.z
    return name && view.scale >= zoom && isInView
  })
  for (const { name, path, length } of visible.sort((a, b) => b.length - a.length)) {
    const textWidth = context.measureText(name).width
    if (named.has(name) || length * view.scale < textWidth * 0.8) continue
    const { x, z, heading } = positionAt(path, length / 2)
    const point = view.toPixels(x, z)
    const reach = (textWidth / 2) * Math.abs(Math.cos(heading)) + 8
    const rise = (textWidth / 2) * Math.abs(Math.sin(heading)) + 8
    if (!fits(new DOMRect(point.x - reach, point.y - rise, reach * 2, rise * 2))) continue
    named.add(name)
    context.save()
    context.translate(point.x, point.y)
    context.rotate(Math.cos(heading) < 0 ? heading + Math.PI : heading)
    context.strokeText(name, 0, 0)
    context.fillText(name, 0, 0)
    context.restore()
  }
}
