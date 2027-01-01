import { expect, test } from 'vitest'
import { decodeStreets } from './street.ts'
import { StreetNetwork } from './street-network.ts'

const network = new StreetNetwork(
  decodeStreets({
    names: ['Rúa da Oliva', 'Ponte do Burgo'],
    crossings: [],
    streets: [
      { from: 0, to: 1, kind: 'pedestrian', width: 50, name: 0, path: [0, 0, 500, 0] },
      { from: 1, to: 2, kind: 'pedestrian', width: 50, name: 1, path: [500, 0, 0, 1000], deck: [20, 60] },
    ],
  }),
)

test('finds the closest street', () => {
  const found = network.nearest(20, 3, 30)
  expect(found?.street.name).toBe('Rúa da Oliva')
  expect(found?.along).toBeCloseTo(20)
  expect(found?.distance).toBeCloseTo(3)
})

test('connects streets at junctions', () => {
  expect(network.at(1).map(({ name }) => name)).toEqual(['Rúa da Oliva', 'Ponte do Burgo'])
})

test('bridges hold whoever is on top, and not whoever is below', () => {
  expect(network.deckHeight(50, 50, 4.5)).toBeCloseTo(4)
  expect(network.deckHeight(50, 50, 1)).toBeUndefined()
})
