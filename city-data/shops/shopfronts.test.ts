import { expect, test } from 'vitest'
import type { Building } from '../buildings/buildings.ts'
import { placeShopfronts } from './shopfronts.ts'
import type { Shop } from './shops.ts'

const ring = [{ x: 0, z: 0 }, { x: 5, z: 0 }, { x: 5, z: 2 }, { x: 5, z: 12 }, { x: 0, z: 12 }]
const house = { center: { x: 2.5, z: 6 }, rings: [ring] } as unknown as Building
const shop = { name: 'Chema Sport', trade: 'sport', x: 2.5, z: 0 } as unknown as Shop

test('a shop opens in the closest wall', () => {
  const [front] = placeShopfronts([shop], [house])
  expect(front.z).toBe(0)
})

test('a shop leaves an open ground floor alone', () => {
  const [front] = placeShopfronts([shop], [{ ...house, passages: [0] }])
  expect(front.z).not.toBe(0)
})

test('a shop opens in the building of its address, even when another wall is closer', () => {
  const neighbour = { reference: 'next', center: { x: 7.5, z: 6 }, rings: [ring.map(({ x, z }) => ({ x: x + 5, z }))] } as unknown as Building
  const [front] = placeShopfronts([{ ...shop, home: 'next' }], [house, neighbour])
  expect(front.x).toBeGreaterThan(5)
})

test('a shop with a whole corner has a window in every wall within its reach', () => {
  const fronts = placeShopfronts([{ ...shop, x: 5, z: 0, reach: 5 }], [house])
  expect(new Set(fronts.map(({ heading }) => heading.toFixed(1))).size).toBe(2)
})
