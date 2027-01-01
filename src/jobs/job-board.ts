import { pick } from '../geometry/random.ts'
import type { Player } from '../player/player.ts'
import { DELIVERY_ORIGINS, offerDelivery } from './delivery.ts'
import { canDo, Errand, type ErrandPlan, type Outcome } from './errand.ts'
import type { JobOffer } from './job-offer.ts'
import type { JobPlaces } from './job-places.ts'
import { offerRace } from './race.ts'
import { offerTaxi, TAXI_ORIGINS } from './taxi.ts'

export type JobResult = { plan: ErrandPlan; outcome: Outcome }

const KINDS = [
  { kind: 'taxi', origins: TAXI_ORIGINS, offer: offerTaxi },
  { kind: 'delivery', origins: DELIVERY_ORIGINS, offer: offerDelivery },
]
const OFFERS_OF_EACH = 3
const NEAREST = 25
const FARTHEST = 320
/** People this far behind are forgotten, and much sooner once they have been helped. */
const FORGOTTEN = { waiting: 480, riding: Infinity, helped: 70 }
const APART = 35
const SECONDS_BETWEEN_OFFERS = 0.7
const REACH = { onFoot: 3, driving: 8 }
const SLOW = 4
/** From the middle of the car to the person who has just got out. */
const BESIDE_CAR = 1.8

/** The work that people around the player have, and the one they are doing, if any. */
export class JobBoard {
  current: Errand | undefined
  /** Everyone who has work, rides with the player or has just been helped. */
  people: JobOffer[] = [offerRace()]
  private taken: JobOffer | undefined
  private sinceOffer = Infinity
  private readonly places: JobPlaces

  constructor(places: JobPlaces) {
    this.places = places
  }

  get offers(): JobOffer[] {
    return this.people.filter(({ state }) => state === 'waiting')
  }

  /** The offer of whoever is beside the player. */
  offerFor({ x, z, vehicle, speed }: Player): JobOffer | undefined {
    if (this.current || speed > SLOW) return undefined
    const reach = vehicle ? REACH.driving : REACH.onFoot
    const distanceTo = (offer: JobOffer) => Math.hypot(offer.x - x, offer.z - z)
    return this.offers.filter((offer) => !offer.isDown && distanceTo(offer) < reach).sort((a, b) => distanceTo(a) - distanceTo(b))[0]
  }

  /** Returns whether the player could take it. */
  take(offer: JobOffer, player: Player): boolean {
    if (!canDo(offer.plan, player)) return false
    this.current = new Errand(offer.plan)
    this.taken = offer
    if (offer.plan.kind === 'taxi') offer.state = 'riding'
    if (offer.plan.kind === 'delivery') offer.state = 'helped'
    return true
  }

  quit(player: Player) {
    this.current = undefined
    if (this.taken?.state === 'riding') letOut(this.taken, player)
    this.taken = undefined
  }

  update(seconds: number, player: Player): JobResult | undefined {
    this.sinceOffer += seconds
    if (this.sinceOffer > SECONDS_BETWEEN_OFFERS) {
      this.sinceOffer = 0
      this.renewOffers(player)
    }
    const outcome = this.current?.update(seconds, player)
    if (!this.current || !outcome) return undefined
    const { plan } = this.current
    this.quit(player)
    return { plan, outcome }
  }

  /** One at a time, because each one needs a route. */
  private renewOffers(player: Player) {
    this.people = this.people.filter(
      ({ plan, state, x, z }) => plan.kind === 'race' || Math.hypot(x - player.x, z - player.z) < FORGOTTEN[state],
    )
    const missing = pick(KINDS)
    if (this.offers.filter(({ plan }) => plan.kind === missing.kind).length >= OFFERS_OF_EACH) return
    const origin = this.places.pickBetween(player, NEAREST, FARTHEST, missing.origins)
    if (!origin || this.people.some(({ x, z }) => Math.hypot(x - origin.x, z - origin.z) < APART)) return
    const offer = missing.offer(this.places, origin)
    if (offer) this.people.push(offer)
  }
}

/** On the right, where the pavement is. */
function letOut(passenger: JobOffer, { x, z, heading }: Player) {
  passenger.x = x - Math.sin(heading) * BESIDE_CAR
  passenger.z = z + Math.cos(heading) * BESIDE_CAR
  passenger.heading = heading
  passenger.state = 'helped'
}
