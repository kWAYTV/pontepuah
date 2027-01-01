import { expect, test } from 'vitest'
import type { Color } from '../geography/color.ts'
import { measureHeight } from './building-height.ts'
import { measureRoof } from './building-roof.ts'

const outline = [[{ x: 0, z: 0 }, { x: 12, z: 0 }, { x: 12, z: 10 }, { x: 0, z: 10 }]]
const CLAY_IN_SUN: Color = [200, 140, 110]
const CONCRETE: Color = [170, 168, 165]
const SHADOW: Color = [12, 10, 40]

test('uses the measured height and keeps the floors that fit in it', () => {
  expect(measureHeight(outline, 4, false, () => 13)).toEqual({ height: 13, floors: 4 })
})

test('corrects the floors when they do not fit in the measured height', () => {
  expect(measureHeight(outline, 1, false, () => 15.5).floors).toBe(5)
})

test('estimates the height of buildings the survey did not see', () => {
  expect(measureHeight(outline, 3, false, () => 0)).toEqual({ height: 3 * 3.1, floors: 3 })
})

test('recognises clay tiles even when half of the roof is in shadow', () => {
  expect(measureRoof(outline, ({ x }) => (x < 6 ? SHADOW : CLAY_IN_SUN)).tiled).toBe(true)
  expect(measureRoof(outline, () => CONCRETE).tiled).toBe(false)
})

test('gives roofs in full shadow a neutral color', () => {
  const { roof } = measureRoof(outline, () => SHADOW)
  const [red, green, blue] = [1, 3, 5].map((start) => Number.parseInt(roof.slice(start, start + 2), 16))
  expect(Math.max(red, green, blue) - Math.min(red, green, blue)).toBeLessThan(8)
})
