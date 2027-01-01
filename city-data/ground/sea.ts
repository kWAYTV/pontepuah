import { joinLines } from '../geography/join-lines.ts'
import { area } from '../geography/polygon.ts'
import { fromLatLon, type Point } from '../geography/projection.ts'
import type { MapElement } from '../sources/openstreetmap.ts'

/** The coastline runs up one bank of the Lérez and down the other, and closes outside the area. */
export function readSea(elements: MapElement[]): Point[] {
  const lines = elements
    .filter((element) => element.tags?.natural === 'coastline' && element.geometry)
    .map((element) => element.geometry!.map(fromLatLon))
  const [longest] = joinLines(lines).sort((a, b) => area(b) - area(a))
  if (!longest) throw new Error('No coastline in the OpenStreetMap data')
  return longest
}
