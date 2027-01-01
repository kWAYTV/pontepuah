import { text } from '../language/text.ts'
import type { Place } from '../places/place.ts'
import type { JobOffer } from './job-offer.ts'
import type { JobPlaces } from './job-places.ts'

const METRES_PER_SECOND = 5
const SPARE_SECONDS = 25

export const DELIVERY_ORIGINS: Place['kind'][] = ['food']

export function offerDelivery(places: JobPlaces, kitchen: Place): JobOffer | undefined {
  const door = places.pickBetween(kitchen, 250, 800, ['shop', 'hotel', 'square', 'park', 'sport'])
  const spot = places.besideStreet(kitchen, false)
  if (!door || !spot) return undefined
  const dropOff = places.stopAt(door, text('deliveryDropOff', { place: door.name }), false)
  const distance = places.distanceBetween(spot, dropOff, false)
  return {
    ...spot,
    state: 'waiting',
    from: kitchen.name,
    plan: {
      kind: 'delivery',
      stops: [dropOff],
      timeLimit: Math.round(distance / METRES_PER_SECOND + SPARE_SECONDS),
      pay: Math.round(12 + distance / 25),
    },
  }
}
