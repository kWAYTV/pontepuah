import { expect, test, vi } from 'vitest'
import type { StreetKind, StreetRecord } from '../../city-format/city.ts'
import type { Hazard } from '../player/hazard.ts'
import { decodeStreets, type Street } from '../streets/street.ts'
import { StreetNetwork } from '../streets/street-network.ts'
import { RightOfWay } from './right-of-way.ts'
import { TrafficCar } from './traffic-car.ts'

const walker = { x: 500, z: 500, radius: 0.3, velocityX: 0, velocityZ: 0, isOnFoot: true } as unknown as Hazard

/** Four streets that meet at the origin. Cars drive in from their far end. */
function crossroads(eastWest: StreetKind, northSouth: StreetKind, roundabout?: 1) {
  const arm = (from: number, kind: StreetKind, x: number, z: number): StreetRecord => ({ from, to: 0, kind, width: 60, name: -1, path: [x, z, -x, -z] })
  const streets = decodeStreets({
    names: [], crossings: [],
    streets: [arm(1, eastWest, -500, 0), { ...arm(2, northSouth, 0, 500), ...(roundabout && { roundabout }) }, arm(3, eastWest, 500, 0), arm(4, northSouth, 0, -500)],
  })
  const [west, south, east] = streets.map((street) => new TrafficCar('car', street, true, 42))
  for (const car of [west, south, east]) car.speed = 5
  return { rules: new RightOfWay(new StreetNetwork(streets)), west, south, east, streets }
}

/** Fixes the turn that a driver would choose by chance. */
function towards({ journey }: TrafficCar, street: Street) {
  vi.spyOn(journey, 'next').mockReturnValue({ street, forward: false, after: journey.street })
}

test('the bigger street goes first', () => {
  const { rules, west, south } = crossroads('secondary', 'residential')
  expect(rules.mustWait(south, [west, south], walker, 0.1)).toBe(true)
  expect(rules.mustWait(west, [west, south], walker, 0.1)).toBe(false)
})

test('on equal streets whoever comes from the right goes first, and nobody waits for the car in front of them', () => {
  const { rules, west, south, east, streets } = crossroads('residential', 'residential')
  expect(rules.mustWait(west, [west, south], walker, 0.1)).toBe(true)
  expect(rules.mustWait(south, [west, south], walker, 0.1)).toBe(false)
  towards(west, streets[2])
  expect(rules.mustWait(west, [west, east], walker, 0.1)).toBe(false)
})

test('cars on a roundabout go first', () => {
  const { rules, west, south } = crossroads('primary', 'residential', 1)
  expect(rules.mustWait(west, [west, south], walker, 0.1)).toBe(true)
  expect(rules.mustWait(south, [west, south], walker, 0.1)).toBe(false)
})

test('nobody waits forever', () => {
  const { rules, west, south } = crossroads('secondary', 'residential')
  let seconds = 0
  while (rules.mustWait(south, [west, south], walker, 0.5) && seconds < 60) seconds += 0.5
  expect(seconds).toBeLessThan(10)
})

test('whoever turns left lets oncoming cars through', () => {
  // The arms are west, south, east and north. Coming from the east, south is to the left.
  const { rules, west, east, streets } = crossroads('residential', 'residential')
  towards(west, streets[2])
  towards(east, streets[1])
  expect(rules.mustWait(east, [west, east], walker, 0.1)).toBe(true)
  expect(rules.mustWait(west, [west, east], walker, 0.1)).toBe(false)
})
