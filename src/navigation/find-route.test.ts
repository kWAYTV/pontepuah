import { expect, test } from 'vitest'
import type { StreetRecord } from '../../city-format/city.ts'
import { StreetNetwork } from '../streets/street-network.ts'
import { decodeStreets } from '../streets/street.ts'
import { findRoute, routeLength } from './find-route.ts'

const street = (from: number, to: number, path: number[], extra: Partial<StreetRecord> = {}): StreetRecord => ({
  from,
  to,
  path,
  kind: 'residential',
  width: 50,
  name: -1,
  ...extra,
})

/** A direct pedestrian street, and a way round for cars. */
const network = new StreetNetwork(
  decodeStreets({
    names: [],
    crossings: [],
    streets: [
      street(0, 1, [0, 0, 100, 0]),
      street(1, 2, [100, 0, 1000, 0], { kind: 'pedestrian' }),
      street(1, 3, [100, 0, 0, 300]),
      street(3, 4, [100, 300, 1000, 0]),
      street(4, 2, [1100, 300, 0, -300]),
      street(2, 5, [1100, 0, 100, 0]),
    ],
  }),
)

test('walks the short way and drives around', () => {
  const from = { x: 2, z: 0 }
  const to = { x: 118, z: 0 }
  expect(routeLength(findRoute(network, from, to, false))).toBeCloseTo(116)
  expect(routeLength(findRoute(network, from, to, true))).toBeCloseTo(176)
})
