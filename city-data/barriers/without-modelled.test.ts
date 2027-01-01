import { expect, test } from 'vitest'
import type { Barrier } from './barriers.ts'
import { withoutModelled } from './without-modelled.ts'

const at = (x: number, z: number) => ({ x, z })
const wall = (...points: Barrier['points']): Barrier => ({ kind: 'wall', height: 1.8, points })
const modelled = [[at(0, 0), at(10, 0), at(10, 0.3), at(0, 0.3)]]

test('a wall that a model has already is left out', () => {
  expect(withoutModelled([wall(at(0, 1), at(5, 1), at(10, 1))], modelled)).toEqual([])
})

test('a wall that only starts at a model stays', () => {
  const garden = wall(at(10, 1), at(20, 1))
  expect(withoutModelled([garden], modelled)).toEqual([garden])
})
