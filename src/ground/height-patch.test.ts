import { expect, test } from 'vitest'
import { HEIGHTS_PER_SIDE, HEIGHT_STEP } from '../../city-format/area.ts'
import { heightInPatch } from './height-patch.ts'

const slope = Float32Array.from({ length: HEIGHTS_PER_SIDE ** 2 }, (_, i) => {
  return (i % HEIGHTS_PER_SIDE) * 2 + Math.floor(i / HEIGHTS_PER_SIDE)
})

test('interpolates between samples', () => {
  expect(heightInPatch(slope, HEIGHT_STEP * 1.5, HEIGHT_STEP * 3.25)).toBeCloseTo(6.25)
  expect(heightInPatch(slope, HEIGHT_STEP * 1.9, HEIGHT_STEP * 3.8)).toBeCloseTo(7.6)
})

test('stays on the tile beyond its edges', () => {
  expect(heightInPatch(slope, -40, -40)).toBeCloseTo(0)
})
