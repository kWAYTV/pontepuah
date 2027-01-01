import { expect, test } from 'vitest'
import { LandmarkFloors } from './landmark-floors.ts'

const floors = new LandmarkFloors([
  {
    id: 'stairs',
    x: 0,
    y: 10,
    z: 0,
    walls: [],
    floors: [[[0, 0, 0], [20, 0, 4], [0, 10, 0]]],
  },
])

test('stairs rise along their slope, above the foot of the landmark', () => {
  expect(floors.heightAt(10, 2, 0)).toBeCloseTo(12)
})

test('there is nothing to stand on beside the floors', () => {
  expect(floors.heightAt(19, 9, 0)).toBeUndefined()
})

test('a room upstairs only holds those who climbed to it', () => {
  const floor = (height: number): [number, number, number][] => [[0, 0, height], [20, 0, height], [0, 20, height]]
  const bar = new LandmarkFloors([{ id: 'bar', x: 0, y: 5, z: 0, walls: [], floors: [floor(0), floor(3)], rooms: [] }])
  expect(bar.heightAt(4, 4, 5)).toBeCloseTo(5)
  expect(bar.heightAt(4, 4, 7.6)).toBeCloseTo(8)
  expect(bar.heightAt(4, 4, -Infinity)).toBeCloseTo(5)
})
