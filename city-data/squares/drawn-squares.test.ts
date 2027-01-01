import { expect, test } from 'vitest'
import { fillPits, parseSquare, redrawLand, replantSquares } from './drawn-squares.ts'

const square = parseSquare({
  outline: [[0, 0], [40, 0], [40, 40], [0, 40]],
  land: [
    { kind: 'plaza', surface: 'slabs', ring: [[0, 0], [40, 0], [40, 40], [0, 40]] },
    { kind: 'grass', ring: [[5, 5], [15, 5], [15, 15], [5, 15]] },
  ],
  pits: [[[20, 20], [30, 20], [30, 30], [20, 30]]],
  planted: [[0, 0], [44, 0], [44, 44], [0, 44]],
  trees: [[10, 10, 8]],
  benches: [[20, 20, 90]],
})
const ringAt = (x: number, size: number) => [{ x, z: 0 }, { x: x + size, z: 0 }, { x: x + size, z: size }, { x, z: size }]

test('a drawn square replaces the land of the map inside it, and nothing around it', () => {
  const land = redrawLand([{ kind: 'urban', ring: ringAt(-100, 300) }, { kind: 'playground', ring: ringAt(10, 20) }, { kind: 'garden', ring: ringAt(60, 20) }], [square])
  expect(land.map(({ kind }) => kind)).toEqual(['urban', 'plaza', 'garden', 'grass'])
})

test('only its own trees stand in a drawn square', () => {
  const trees = replantSquares([{ kind: 'broadleaf', x: 30, z: 30, height: 5 }, { kind: 'pine', x: 50, z: 5, height: 12 }], [square])
  expect(trees.map(({ x }) => x)).toEqual([50, 10])
})

test('the ground runs on over a pit', () => {
  const surveyed = ({ x, z }: { x: number; z: number }) => (Math.hypot(x - 25, z - 25) < 4 ? 2 : 10)
  const groundAt = fillPits(surveyed, [square])
  expect(groundAt({ x: 25, z: 25 })).toBeCloseTo(10)
  expect(groundAt({ x: 5, z: 5 })).toBe(10)
})
