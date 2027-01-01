import { expect, test } from 'vitest'
import type { Player } from '../player/player.ts'
import { Errand, type Stop } from './errand.ts'

const stop = (x: number): Stop => ({ x, z: 0, name: '', task: '', radius: 5, mustStop: false })
const playerAt = (x: number) => ({ x, z: 0, speed: 0 }) as Player
const plan = { kind: 'delivery' as const, stops: [stop(100)], timeLimit: 60, pay: 20 }

test('arriving early earns a tip', () => {
  const errand = new Errand(plan)
  errand.update(20, playerAt(50))
  expect(errand.clock).toBe(40)
  expect(errand.update(10, playerAt(100))).toEqual({ pay: 20, tip: 5, seconds: 30 })
})

test('fails when time runs out', () => {
  expect(new Errand(plan).update(61, playerAt(50))).toBe('failed')
})

test('goes through every stop in order', () => {
  const errand = new Errand({ ...plan, stops: [stop(0), stop(100)] })
  expect(errand.update(1, playerAt(100))).toBeUndefined()
  expect(errand.update(1, playerAt(0))).toBeUndefined()
  expect(errand.update(1, playerAt(100))).toMatchObject({ seconds: 3 })
})

test('a taxi needs a car', () => {
  const errand = new Errand({ ...plan, needsCar: true })
  expect(errand.update(1, playerAt(100))).toBeUndefined()
})
