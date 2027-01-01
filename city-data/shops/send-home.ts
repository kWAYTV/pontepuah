import type { Door } from '../sources/doors.ts'
import { homeOfAddress } from './home-of-address.ts'
import type { Shop } from './shops.ts'

/** Moves shops to the door their address names: the lists often pin them a few houses away. */
export function sendHome(shops: Shop[], doors: Door[]): Shop[] {
  return shops.map((shop) => {
    const door = shop.address && homeOfAddress(shop.address, shop, doors)
    return door ? { ...shop, x: door.x, z: door.z, home: door.reference } : shop
  })
}
