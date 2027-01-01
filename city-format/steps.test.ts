import { expect, test } from 'vitest'
import { fromSteps, toSteps } from './steps.ts'

test('steps restore the original path', () => {
  const path = [120, -40, 130, -35, 128, 0]
  expect(toSteps(path, 2)).toEqual([120, -40, 10, 5, -2, 35])
  expect(fromSteps(toSteps(path, 2), 2)).toEqual(path)
})
