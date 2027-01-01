import { expect, test } from 'vitest'
import type { Street } from './streets.ts'
import { endAtBuildings } from './indoor-roads.ts'

const road = { kind: 'service', width: 4, from: 1, to: 2, nodes: [1, 2], bridge: false, points: [{ x: 0, z: 0 }, { x: 100, z: 0 }] } as unknown as Street
const building = (left: number, right: number) => ({ rings: [[{ x: left, z: -20 }, { x: right, z: -20 }, { x: right, z: 20 }, { x: left, z: 20 }]] })

test('a service road stops at the walls of a long building and goes on behind it', () => {
  const [before, after, ...rest] = endAtBuildings([road], [building(30, 70)])
  expect(rest).toEqual([])
  expect(Math.abs(before.points.at(-1)!.x - 30)).toBeLessThan(1.5)
  expect(Math.abs(after.points[0].x - 70)).toBeLessThan(1.5)
  expect([before.from, after.to]).toEqual([1, 2])
})

test('a passage through a block stays', () => {
  expect(endAtBuildings([road], [building(40, 55)])).toEqual([road])
})
