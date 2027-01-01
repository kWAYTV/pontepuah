import { text } from '../language/text.ts'
import type { Place } from '../places/place.ts'
import type { JobOffer } from './job-offer.ts'
import type { JobPlaces } from './job-places.ts'

const METRES_PER_SECOND = 8
const SPARE_SECONDS = 25

export const TAXI_ORIGINS: Place['kind'][] = ['landmark', 'square', 'hotel']

export function offerTaxi(places: JobPlaces, origin: Place): JobOffer | undefined {
  const end = places.pickBetween(origin, 500, 1800, ['landmark', 'square', 'hotel', 'park', 'sport'])
  const spot = places.besideStreet(origin, true)
  if (!end || !spot) return undefined
  const dropOff = places.stopAt(end, text('taxiDropOff', { place: end.name }), true)
  const distance = places.distanceBetween(spot, dropOff, true)
  return {
    ...spot,
    state: 'waiting',
    from: origin.name,
    plan: {
      kind: 'taxi',
      stops: [dropOff],
      timeLimit: Math.round(distance / METRES_PER_SECOND + SPARE_SECONDS),
      pay: Math.round(20 + distance / 30),
      needsCar: true,
    },
  }
}
