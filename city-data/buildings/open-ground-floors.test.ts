import { expect, test } from 'vitest'
import type { Building } from './buildings.ts'
import { openGroundFloors } from './open-ground-floors.ts'

const at = (x: number, z: number) => ({ x, z })
const house = { rings: [[at(0, 0), at(10, 0), at(10, 8), at(0, 8)]] } as Building
const opening = (...corners: [x: number, z: number][]) => ({ ring: corners.map(([x, z]) => at(x, z)) })

test('a venue opens only the part of the front it has', () => {
  const [opened] = openGroundFloors([house], [opening([2, -1], [5, -1], [5, 6], [2, 6])])
  expect(opened.rings[0]).toEqual([at(0, 0), at(2, 0), at(5, 0), at(10, 0), at(10, 8), at(0, 8)])
  expect(opened.passages).toEqual([1])
})

test('passages that were already there stay open', () => {
  const [opened] = openGroundFloors([{ ...house, passages: [2] }], [opening([-1, -1], [4, -1], [4, 6], [-1, 6])])
  expect(opened.rings[0]).toHaveLength(6)
  expect(opened.passages).toEqual([0, 3, 5])
})

test('other buildings stay as they are', () => {
  expect(openGroundFloors([house], [opening([20, 0], [30, 0], [30, 9])])[0]).toBe(house)
})

test('a front taller than a floor leaves fewer and taller floors', () => {
  const front = opening([2, -1], [5, -1], [5, 6], [2, 6])
  const tall = { ...house, floors: 3, height: 10.8 }
  expect(openGroundFloors([tall], [{ ...front, top: 5.3 }])[0].floors).toBe(2)
  expect(openGroundFloors([tall], [{ ...front, top: 3.5 }])[0].floors).toBe(3)
})
