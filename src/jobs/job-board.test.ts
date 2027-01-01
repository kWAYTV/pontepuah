import { expect, test } from 'vitest'
import type { Place } from '../places/place.ts'
import type { Player } from '../player/player.ts'
import { decodeStreets } from '../streets/street.ts'
import { StreetNetwork } from '../streets/street-network.ts'
import { JobBoard } from './job-board.ts'
import { JobPlaces } from './job-places.ts'

const streets = new StreetNetwork(decodeStreets({ names: [], crossings: [], streets: [{ from: 0, to: 1, kind: 'residential', width: 60, name: -1, path: [0, 0, 9000, 0] }] }))
const places: Place[] = [
  { name: 'Bar', kind: 'food', x: 60, z: 8 },
  { name: 'Praza', kind: 'square', x: 120, z: 8 },
  { name: 'Hotel', kind: 'hotel', x: 800, z: 8 },
]
const playerAt = (x: number, vehicle?: string, z = 0) => ({ x, z, speed: 0, heading: 0, vehicle: vehicle && { kind: vehicle } }) as unknown as Player

function boardNear(x: number): JobBoard {
  const board = new JobBoard(new JobPlaces(places, streets))
  for (let i = 0; i < 60; i++) board.update(1, playerAt(x))
  return board
}

test('people near the player offer work, and the player takes it beside them', () => {
  const board = boardNear(0)
  expect(board.offers.map(({ plan }) => plan.kind).sort()).toEqual(['delivery', 'race', 'taxi'])
  expect(board.offerFor(playerAt(0))).toBeUndefined()
  const offer = board.offerFor(playerAt(60, undefined, 2))!
  expect(offer.from).toBe('Bar')
  expect(board.take(offer, playerAt(60))).toBe(true)
  expect(board.offers).not.toContain(offer)
  expect(board.current?.stop.name).toBe('Hotel')
})

test('passengers only get into cars', () => {
  const board = boardNear(0)
  const offer = board.offers.find(({ plan }) => plan.kind === 'taxi')!
  expect(board.take(offer, playerAt(120))).toBe(false)
  expect(board.take(offer, playerAt(120, 'scooter'))).toBe(false)
  expect(board.take(offer, playerAt(120, 'car'))).toBe(true)
  expect(offer.state).toBe('riding')
  expect(board.update(1, playerAt(800, 'car'))).toMatchObject({ plan: offer.plan })
  expect(offer).toMatchObject({ state: 'helped', x: 800 })
})
