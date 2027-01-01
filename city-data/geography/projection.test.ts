import { expect, test } from 'vitest'
import { fromLatLon, fromUtm, toLatLon } from './projection.ts'

test('A Peregrina is the origin', () => {
  const { x, z } = fromLatLon({ lat: 42.43096, lon: -8.64434 })
  expect(x).toBeCloseTo(0, 3)
  expect(z).toBeCloseTo(0, 3)
})

test('converts to metres and back', () => {
  const start = { x: 2100, z: -1800 }
  const end = fromLatLon(toLatLon(start))
  expect(end.x).toBeCloseTo(start.x, 2)
  expect(end.z).toBeCloseTo(start.z, 2)
})

test('north is negative z', () => {
  expect(fromUtm(529000, 4698000).z).toBeLessThan(fromUtm(529000, 4697000).z)
})
