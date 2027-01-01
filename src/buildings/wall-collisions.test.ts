import { expect, test } from 'vitest'
import { WallCollisions } from './wall-collisions.ts'

const walls = new WallCollisions()
walls.add('test', Float32Array.from([0, 0, 10, 0, 6, 0]), 100, 100)

test('pushes a circle back to its radius', () => {
  const contact = walls.pushOut(105, 100.2, 0.5, 0)
  expect(contact?.z).toBeCloseTo(100.5)
  expect(contact?.normalZ).toBeCloseTo(1)
})

test('lets things pass above the wall', () => {
  expect(walls.pushOut(105, 100.2, 0.5, 7)).toBeUndefined()
})

test('lets things pass under a bridge railing', () => {
  const railing = new WallCollisions()
  railing.add('bridge', Float32Array.from([0, 0, 10, 0, 9, 7]), 0, 0)
  expect(railing.pushOut(5, 0.2, 0.5, 1)).toBeUndefined()
  expect(railing.pushOut(5, 0.2, 0.5, 8)).toBeDefined()
})

test('stops the camera at the wall', () => {
  expect(walls.clearFraction(105, 2, 98, 105, 2, 102)).toBeCloseTo(0.5)
  expect(walls.clearFraction(105, 9, 98, 105, 9, 102)).toBe(1)
})
