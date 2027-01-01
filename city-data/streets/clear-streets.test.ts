import { expect, test } from 'vitest'
import type { Building } from '../buildings/buildings.ts'
import { contains, distanceToRing } from '../geography/polygon.ts'
import type { Point } from '../geography/projection.ts'
import { densify } from '../geography/densify.ts'
import { clearStreets } from './clear-streets.ts'
import type { Street } from './streets.ts'

const streetAlong = (points: Point[]) => ({ from: 1, to: 2, width: 4, bridge: false, points }) as unknown as Street
const block = (x: number, z: number, width: number, depth: number) => ({
  rings: [[{ x, z }, { x: x + width, z }, { x: x + width, z: z + depth }, { x, z: z + depth }]],
}) as unknown as Building
const straight = [{ x: 0, z: 0 }, { x: 40, z: 0 }]

test('a street that clips the corner of a building goes around it', () => {
  const building = block(15, -10, 10, 11.2)
  const [{ points }] = clearStreets([streetAlong(straight)], [building])
  for (const point of densify(points, 0.5)) {
    expect(contains(building.rings[0], point)).toBe(false)
    expect(distanceToRing(building.rings[0], point, 5)).toBeGreaterThan(0.95)
  }
  expect([points[0], points.at(-1)]).toEqual(straight)
})

test('a street that goes through a building keeps going straight', () => {
  const [{ points }] = clearStreets([streetAlong(straight)], [block(15, -20, 10, 40)])
  expect(points.every(({ z }) => Math.abs(z) < 0.3)).toBe(true)
})
