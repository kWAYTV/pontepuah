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
