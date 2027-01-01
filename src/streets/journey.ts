import type { StreetNetwork } from './street-network.ts'
import { heightAlong } from './height-along.ts'
import type { Street } from './street.ts'
import { positionAt } from './walk-along.ts'

type AcceptsStreet = (street: Street, forward: boolean) => boolean

export type Turn = 'left' | 'right'

/** Sine of the slightest turn worth signalling. */
const SHARP_ENOUGH = 0.5
/** Cosine of the turn from which someone is going back where they came from. */
const TURNING_BACK = -0.7

interface NextStreet {
  street: Street
  forward: boolean
  after: Street
}

/** Something going along the streets, turning at random at each junction. */
export class Journey {
  street: Street
  forward: boolean
  /** Metres since entering the street. */
  travelled: number
  private chosen: NextStreet | undefined

  constructor(street: Street, forward: boolean, travelled = 0) {
    this.street = street
    this.forward = forward
    this.travelled = travelled
  }

  get remaining(): number {
    return this.street.length - this.travelled
  }

  /** The junction at the end of this street. */
  get junction(): number {
    return this.forward ? this.street.to : this.street.from
  }

  /** Position `offset` metres to the right of the centre line, `ahead` metres further on. */
  position(offset: number, ahead = 0) {
    const travelled = Math.min(this.travelled + ahead, this.street.length)
    const along = this.forward ? travelled : this.street.length - travelled
    const { x, z, heading: pathHeading } = positionAt(this.street.path, along)
    const heading = this.forward ? pathHeading : pathHeading + Math.PI
    return {
      x: x - Math.sin(heading) * offset,
      z: z + Math.cos(heading) * offset,
      heading,
      deck: heightAlong(this.street, along),
    }
  }

  /** Chooses the street after this one, once. Undefined at a dead end. */
  next(network: StreetNetwork, accepts: AcceptsStreet): NextStreet | undefined {
    if (this.chosen?.after === this.street) return this.chosen
    const { junction } = this
    const options = network
      .at(junction)
      .filter((street) => street !== this.street)
      .map((street) => ({ street, forward: street.from === junction, after: this.street }))
      .filter(({ street, forward }) => accepts(street, forward))
    const onwards = options.filter((option) => !this.turnsBack(option))
    const choices = onwards.length > 0 ? onwards : options
    this.chosen = choices[Math.floor(Math.random() * choices.length)]
    return this.chosen
  }

  /** Where a road splits in two, its other half leads back. */
  private turnsBack(next: NextStreet): boolean {
    return Math.cos(this.turnInto(next)) < TURNING_BACK
  }

  private turnInto({ street, forward }: NextStreet): number {
    return new Journey(street, forward, 1).position(0).heading - this.position(0, this.remaining).heading
  }

  /** Which way it turns at the next junction, if it does. */
  turnAhead(network: StreetNetwork, accepts: AcceptsStreet): Turn | undefined {
    const next = this.next(network, accepts)
    const side = next ? Math.sin(this.turnInto(next)) : 0
    if (Math.abs(side) < SHARP_ENOUGH) return undefined
    return side < 0 ? 'left' : 'right'
  }

  /** Returns false at a dead end. */
  advance(distance: number, network: StreetNetwork, accepts: AcceptsStreet): boolean {
    this.travelled += distance
    while (this.travelled > this.street.length) {
      const next = this.next(network, accepts)
      if (!next) {
        this.travelled = this.street.length
        return false
      }
      this.travelled -= this.street.length
      this.street = next.street
      this.forward = next.forward
      this.chosen = undefined
    }
    return true
  }
}
