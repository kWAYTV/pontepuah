import { expect, test } from 'vitest'
import type { LandmarkRecord } from '../../city-format/city.ts'
import { Cellars } from './cellars.ts'

test('the ground is open only over the cellar, whichever way its ring turns', () => {
  const ring: [number, number][] = [[2, 2], [8, 2], [8, 12], [2, 12]]
  for (const cellar of [ring, ring.toReversed()]) {
    const cellars = new Cellars([{ cellar } as LandmarkRecord])
    expect(cellars.has(5, 5)).toBe(true)
    expect(cellars.has(1, 5)).toBe(false)
    expect(cellars.has(5, 13)).toBe(false)
  }
})
