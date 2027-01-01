import { distanceToSegment } from '../geography/polygon.ts'
import type { Point } from '../geography/projection.ts'
import type { Barrier } from './barriers.ts'

/** How far the map and a model may disagree about the same wall. */
const SAME_WALL = 1.5

/** Leaves out the walls and fences of the map that a landmark's model already has. `outlines` are the solid parts of the models. */
export function withoutModelled(barriers: Barrier[], outlines: Point[][]): Barrier[] {
  const isModelled = (point: Point) =>
    outlines.some((ring) => ring.some((a, i) => distanceToSegment(point, a, ring[(i + 1) % ring.length]) < SAME_WALL))
  return barriers.filter(({ points }) => !points.every(isModelled))
}
