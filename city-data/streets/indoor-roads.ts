import type { BuildingOutline } from '../buildings/building-outlines.ts'
import { WallRoom } from '../buildings/wall-room.ts'
import { densify } from '../geography/densify.ts'
import { pathLength, slicePath } from '../geography/path-slices.ts'
import { addJunction } from './added-junctions.ts'
import type { Street } from './streets.ts'

/** A passage through a block of flats is shorter than this. */
const LONGEST_PASSAGE = 25
const SHORTEST_REST = 4
const SPACING = 1

/** The map keeps service roads that go lengthwise through a building put up later. Leaves out the part indoors. */
export function endAtBuildings(streets: Street[], buildings: Pick<BuildingOutline, 'rings'>[]): Street[] {
  const walls = new WallRoom(buildings, SPACING)
  return streets.flatMap((street) => {
    if (street.kind !== 'service' || street.bridge) return [street]
    const total = pathLength(street.points)
    const indoors = stretchesIndoors(street, total, walls)
    if (indoors.length === 0) return [street]
    const ends = [0, ...indoors.flat(), total]
    return Array.from({ length: ends.length / 2 }, (_, i) => [ends[i * 2], ends[i * 2 + 1]])
      .filter(([start, end]) => end - start > SHORTEST_REST)
      .map(([start, end]): Street => {
        const from = start === 0 ? street.from : addJunction()
        const to = end === total ? street.to : addJunction()
        return { ...street, from, to, nodes: [from, to], points: slicePath(street.points, start, end) }
      })
  })
}

function stretchesIndoors({ points }: Street, total: number, walls: WallRoom): [start: number, end: number][] {
  const dense = densify(points, SPACING)
  const stretches: [number, number][] = []
  let walked = 0
  let entered: number | undefined
  dense.forEach((point, i) => {
    if (i > 0) walked += Math.hypot(point.x - dense[i - 1].x, point.z - dense[i - 1].z)
    const isInside = walls.at(point).isInside
    if (isInside) entered ??= walked
    if (entered === undefined || (isInside && i < dense.length - 1)) return
    if (walked - entered > LONGEST_PASSAGE) stretches.push([entered, isInside ? total : walked])
    entered = undefined
  })
  return stretches
}
