import { expect, test } from 'vitest'
import { Journey } from './journey.ts'
import { decodeStreets } from './street.ts'
import { StreetNetwork } from './street-network.ts'

const network = new StreetNetwork(
  decodeStreets({
    names: [],
    crossings: [],
    streets: [
      { from: 0, to: 1, kind: 'residential', width: 60, name: -1, path: [0, 0, 100, 0] },
      { from: 2, to: 1, kind: 'residential', width: 60, name: -1, path: [100, 100, 0, -100] },
    ],
  }),
)

test('keeps to the right', () => {
  const journey = new Journey(network.streets[0], true, 5)
  expect(journey.position(1.5)).toMatchObject({ x: 5, z: 1.5 })
  expect(new Journey(network.streets[0], false, 5).position(1.5).z).toBeCloseTo(-1.5)
})

test('continues on the next street, even against its drawing direction', () => {
  const journey = new Journey(network.streets[0], true, 8)
  expect(journey.advance(5, network, () => true)).toBe(true)
  expect(journey.street).toBe(network.streets[1])
  expect(journey.forward).toBe(false)
  expect(journey.position(0).z).toBeCloseTo(3)
})

test('stops at a dead end', () => {
  expect(new Journey(network.streets[0], true, 8).advance(5, network, () => false)).toBe(false)
})

test('never turns back where a road splits in two', () => {
  const split = new StreetNetwork(
    decodeStreets({
      names: [],
      crossings: [],
      streets: [
        { from: 0, to: 1, kind: 'residential', width: 60, name: -1, path: [0, 0, 100, 0] },
        { from: 1, to: 2, kind: 'residential', width: 60, name: -1, path: [100, 0, 100, 0] },
        { from: 1, to: 3, kind: 'residential', width: 60, name: -1, path: [100, 0, -100, 10] },
      ],
    }),
  )
  for (let i = 0; i < 30; i++) expect(new Journey(split.streets[0], true).next(split, () => true)?.street).toBe(split.streets[1])
})
