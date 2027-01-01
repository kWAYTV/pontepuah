import type { VehiclePose } from '../driving/fleet.ts'
import type { VehicleShape } from './vehicle-shape.ts'

/** A place seen from a vehicle, in metres: along it to the front, up from the ground, and aside to its right. */
export interface FromVehicle {
  along: number
  up: number
  aside: number
}

export interface Push {
  x: number
  y: number
  z: number
}

/** Farther than this in one frame, a vehicle has been moved instead of driven. */
const LONGEST_MOVE = 8
const ON_TOP = 0.03
const INSIDE = 0.02
/** From just under the top the way out is up. */
const ALMOST_OUT = 0.15
/** What is higher than this, like the windscreen seen from the bonnet, stops people instead of lifting them. */
const STEP = 0.12
const SLOPE_REACH = 0.12
/** Metres per second. */
const MOVING = 0.3

/** A vehicle during one frame, as the people it hits feel it. */
export class StrikingVehicle {
  readonly shape: VehicleShape
  velocityX = 0
  velocityZ = 0
  /** What the people it hit pushed back with, in kilos by metres per second. */
  recoilX = 0
  recoilZ = 0
  x = 0
  z = 0
  private y = 0
  private heading = 0
  private pitch = 0
  private turning = 0
  private seconds = 1 / 60

  constructor(shape: VehicleShape, { x, z, heading }: VehiclePose) {
    this.shape = shape
    Object.assign(this, { x, z, heading })
  }

  /** Measures how it moved since the last frame. */
  follow({ x, y, z, heading, pitch }: VehiclePose, seconds: number) {
    const isDriven = Math.hypot(x - this.x, z - this.z) < LONGEST_MOVE
    this.velocityX = isDriven ? (x - this.x) / seconds : 0
    this.velocityZ = isDriven ? (z - this.z) / seconds : 0
    this.turning = Math.atan2(Math.sin(heading - this.heading), Math.cos(heading - this.heading)) / seconds
    Object.assign(this, { x, y, z, heading, pitch, seconds, recoilX: 0, recoilZ: 0 })
  }

  get isMoving(): boolean {
    return Math.hypot(this.velocityX, this.velocityZ) > MOVING
  }

  speedAt(x: number, z: number, out: Push) {
    out.x = this.velocityX - this.turning * (z - this.z)
    out.y = 0
    out.z = this.velocityZ + this.turning * (x - this.x)
  }

  /** Where a place is, seen from the vehicle at some `moment` of the frame, from 0 to 1. */
  see(x: number, y: number, z: number, moment: number, out: FromVehicle) {
    const ago = (1 - moment) * this.seconds
    const heading = this.heading - this.turning * ago
    const [cos, sin] = [Math.cos(heading), Math.sin(heading)]
    const dx = x - (this.x - this.velocityX * ago)
    const dz = z - (this.z - this.velocityZ * ago)
    const along = dx * cos + dz * sin
    const up = y - this.y
    out.along = along * Math.cos(this.pitch) + up * Math.sin(this.pitch)
    out.up = up * Math.cos(this.pitch) - along * Math.sin(this.pitch)
    out.aside = dz * cos - dx * sin
  }

  /** Moves a ball out of the body, through the side it came in by. Returns false when it was not inside. */
  pushOut(points: Float64Array, o: number, was: FromVehicle, now: FromVehicle, radius: number, moment: number, normal: Push): boolean {
    const { shape } = this
    if (!shape.touches(now.along, now.up, now.aside, radius)) return false
    const side = shape.halfWidthAt(now.along) + radius
    const [front, back] = [shape.front + radius, shape.back - radius]
    const top = shape.topAt(now.along, now.aside) + radius
    const topBefore = shape.topAt(was.along, was.aside) + radius
    let [alongNormal, upNormal, asideNormal] = [0, 0, 0]
    const isFromAbove = was.up >= topBefore - ON_TOP
    const exits = [front - now.along, now.along - back, side - now.aside, now.aside + side]
    const nearest = exits.indexOf(Math.min(...exits))
    if (isFromAbove && top > topBefore + STEP) {
      const length = Math.hypot(now.along - was.along, now.aside - was.aside) || 1
      alongNormal = (was.along - now.along) / length
      asideNormal = (was.aside - now.aside) / length
      now.along = was.along
      now.aside = was.aside
      now.up = Math.max(now.up, topBefore)
    } else if (isFromAbove || (this.wasInside(was, radius) && top - now.up < Math.min(ALMOST_OUT, exits[nearest]))) {
      now.up = top
      const slopeAlong = (shape.topAt(now.along + SLOPE_REACH, now.aside) - shape.topAt(now.along - SLOPE_REACH, now.aside)) / (SLOPE_REACH * 2)
      const length = Math.hypot(slopeAlong, 1)
      alongNormal = -slopeAlong / length
      upNormal = 1 / length
    } else {
      const exit = this.entry(was, radius) ?? nearest
      if (exit === 0) now.along = front
      else if (exit === 1) now.along = back
      else now.aside = exit === 2 ? side : -side
      alongNormal = exit === 0 ? 1 : exit === 1 ? -1 : 0
      asideNormal = exit === 2 ? 1 : exit === 3 ? -1 : 0
    }
    this.place(points, o, now, moment)
    const [cos, sin] = [Math.cos(this.heading), Math.sin(this.heading)]
    normal.x = alongNormal * cos - asideNormal * sin
    normal.y = upNormal
    normal.z = alongNormal * sin + asideNormal * cos
    return true
  }

  /** Moves someone who stands beside the body, or in it, out of it. */
  keepOut(place: { x: number; y: number; z: number }, radius: number) {
    this.see(place.x, place.y + 1, place.z, 1, seen)
    const side = this.shape.halfWidthAt(seen.along) + radius
    const exits = [this.shape.front + radius - seen.along, seen.along - this.shape.back + radius, side - seen.aside, seen.aside + side]
    const nearest = exits.indexOf(Math.min(...exits))
    const distance = exits[nearest]
    if (distance <= 0) return
    const along = nearest === 0 ? distance : nearest === 1 ? -distance : 0
    const aside = nearest === 2 ? distance : nearest === 3 ? -distance : 0
    place.x += along * Math.cos(this.heading) - aside * Math.sin(this.heading)
    place.z += along * Math.sin(this.heading) + aside * Math.cos(this.heading)
  }

  /** Whether a place is over, under or inside the vehicle. */
  covers(x: number, y: number, z: number, margin: number): boolean {
    this.see(x, y, z, 1, seen)
    const { along, aside } = seen
    return along < this.shape.front + margin && along > this.shape.back - margin && Math.abs(aside) < this.shape.halfWidthAt(along) + margin
  }

  /** Which side something was beyond: the front, the back, the right or the left. */
  private entry({ along, aside }: FromVehicle, radius: number): number | undefined {
    if (along > this.shape.front + radius - INSIDE) return 0
    if (along < this.shape.back - radius + INSIDE) return 1
    const side = this.shape.halfWidthAt(along) + radius - INSIDE
    return aside > side ? 2 : aside < -side ? 3 : undefined
  }

  private wasInside(was: FromVehicle, radius: number): boolean {
    return this.entry(was, radius) === undefined
  }

  private place(points: Float64Array, o: number, { along, up, aside }: FromVehicle, moment: number) {
    const ago = (1 - moment) * this.seconds
    const heading = this.heading - this.turning * ago
    const [cos, sin] = [Math.cos(heading), Math.sin(heading)]
    const level = along * Math.cos(this.pitch) - up * Math.sin(this.pitch)
    points[o] = this.x - this.velocityX * ago + level * cos - aside * sin
    points[o + 1] = this.y + along * Math.sin(this.pitch) + up * Math.cos(this.pitch)
    points[o + 2] = this.z - this.velocityZ * ago + level * sin + aside * cos
  }
}

const seen: FromVehicle = { along: 0, up: 0, aside: 0 }
