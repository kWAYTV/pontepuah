import { expect, test } from 'vitest'
import type { Building } from './buildings.ts'
import { openGroundFloors } from './open-ground-floors.ts'

const at = (x: number, z: number) => ({ x, z })
const house = { rings: [[at(0, 0), at(10, 0), at(10, 8), at(0, 8)]] } as Building

test('a bar opens only the part of the front it has', () => {
  const [opened] = openGroundFloors([house], [[at(2, -1), at(5, -1), at(5, 6), at(2, 6)]])
  expect(opened.rings[0]).toEqual([at(0, 0), at(2, 0), at(5, 0), at(10, 0), at(10, 8), at(0, 8)])
  expect(opened.passages).toEqual([1])
})

test('passages that were already there stay open', () => {
  const [opened] = openGroundFloors([{ ...house, passages: [2] }], [[at(-1, -1), at(4, -1), at(4, 6), at(-1, 6)]])
  expect(opened.rings[0]).toHaveLength(6)
  expect(opened.passages).toEqual([0, 3, 5])
})

test('other buildings stay as they are', () => {
  expect(openGroundFloors([house], [[at(20, 0), at(30, 0), at(30, 9)]])[0]).toBe(house)
})
