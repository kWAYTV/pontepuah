import type { WallCollisions } from '../buildings/wall-collisions.ts'
import type { Footing } from '../ground/footing.ts'
import type { Hazard } from '../player/hazard.ts'
import { Journey } from '../streets/journey.ts'
import type { StreetNetwork } from '../streets/street-network.ts'
import { STREET_RULES } from '../streets/street-rules.ts'
import { isShared, type Street } from '../streets/street.ts'
import type { Pose } from './figures.ts'
import type { MotionName } from './people-file.ts'

/** What everyone needs to find their way. */
export interface Surroundings {
  streets: StreetNetwork
  footing: Footing
  walls: WallCollisions
}

const RADIUS = 0.28
const SHORTEST_FRIGHT = 2.5
const FARTHEST_STREET = 40
const FROM_EDGE = 0.5
/** From the kerb, past the lamps and the trees. */
const FROM_TREES = 1.5
const KNEES = 0.4
const LOOK_AHEAD = 1.4
const RUN_SPEED = 4.2
const TURN_SPEED = 5
const DANGER_SECONDS = 1.3
const PATIENCE_SECONDS = 2.5
const SLOWEST_PROGRESS = 0.3
const ALONE: MotionName[] = ['text', 'phone', 'look', 'idle']

/** One person in the street: walking, or standing with the phone or a friend. */
export class Passerby {
  readonly pose: Pose = { x: 0, y: 0, z: 0, heading: 0, motion: 'idle', travelled: 0, size: 0.93 + Math.random() * 0.11 }
  isPresent = false
  private journey: Journey | undefined
  private standing: MotionName | undefined
  private readonly speed = 1 + Math.random() * 0.5
  private side = Math.random() * 2 - 1
  private stuckFor = 0
  private fright: { x: number; z: number; seconds: number } | undefined

  isWithin(x: number, z: number, radius: number): boolean {
    return this.isPresent && Math.hypot(this.pose.x - x, this.pose.z - z) < radius
  }

  get isStanding(): boolean {
    return this.standing !== undefined
  }

  startWalking(journey: Journey, { footing, walls }: Surroundings) {
    this.journey = journey
    this.standing = undefined
    this.side = Math.random() * 2 - 1
    const { x, z, heading, deck } = journey.position(this.offsetOn(journey.street, journey.forward))
    this.appear(x, z, heading, deck ?? footing.heightAt(x, z, -Infinity), walls)
  }

  stopFor(motion: MotionName = ALONE[Math.floor(Math.random() * ALONE.length)]) {
    this.standing = motion
  }

  /** Joins someone who is standing, face to face. */
  join(friend: Passerby, walls: WallCollisions) {
    const { x, y, z, heading } = friend.pose
    const apart = 0.95
    this.journey = undefined
    this.appear(x + Math.cos(heading) * apart, z + Math.sin(heading) * apart, heading + Math.PI, y, walls)
    friend.stopFor('talk')
    this.stopFor('listen')
  }

  leave() {
    this.isPresent = false
    this.fright = undefined
  }

  /** Runs away from a place for a while. */
  takeFright(x: number, z: number) {
    this.fright = { x, z, seconds: SHORTEST_FRIGHT + Math.random() * SHORTEST_FRIGHT }
    this.standing = undefined
  }

  /** Goes back to walking along the closest street, from wherever they are. */
  walkOn(streets: StreetNetwork) {
    const place = streets.nearest(this.pose.x, this.pose.z, FARTHEST_STREET, isWalkable)
    this.standing = place ? undefined : 'look'
    this.journey = place && new Journey(place.street, true, place.along)
  }

  /** Makes room for whoever is too close. */
  nudge(x: number, z: number) {
    if (this.isStanding) return
    this.pose.x += x
    this.pose.z += z
  }

  update(seconds: number, surroundings: Surroundings, hazard: Hazard) {
    const { pose } = this
    const [startX, startZ] = [pose.x, pose.z]
    const escape = this.escapeFrom(hazard) ?? this.awayFromFright(seconds)
    if (escape !== undefined) this.move(escape, RUN_SPEED, seconds, 'run')
    else if (this.standing) pose.motion = this.standing
    else if (this.journey) this.follow(this.journey, seconds, surroundings.streets)

    if (!this.standing || escape !== undefined) {
      const contact = surroundings.walls.pushOut(pose.x, pose.z, RADIUS, pose.y + KNEES)
      if (contact) Object.assign(pose, { x: contact.x, z: contact.z })
    }
    const ground = surroundings.footing.heightAt(pose.x, pose.z, pose.y)
    pose.y += (ground - pose.y) * Math.min(seconds * 14, 1)
    pose.travelled = Math.hypot(pose.x - startX, pose.z - startZ)
    this.giveUpWhenStuck(seconds)
  }

  private appear(x: number, z: number, heading: number, y: number, walls: WallCollisions) {
    const contact = walls.pushOut(x, z, RADIUS, y + KNEES)
    Object.assign(this.pose, { x: contact?.x ?? x, z: contact?.z ?? z, y, heading })
    this.isPresent = true
    this.stuckFor = 0
  }

  private follow(journey: Journey, seconds: number, streets: StreetNetwork) {
    const { pose } = this
    let target = journey.position(this.offsetOn(journey.street, journey.forward), LOOK_AHEAD)
    // The goal waits for whoever goes around a corner or a neighbour.
    if (Math.hypot(target.x - pose.x, target.z - pose.z) < LOOK_AHEAD * 1.8) {
      const { street } = journey
      if (!journey.advance(this.speed * seconds, streets, isWalkable)) this.turnBack(journey)
      else if (journey.street !== street) this.keepSide(journey)
      target = journey.position(this.offsetOn(journey.street, journey.forward), LOOK_AHEAD)
    }
    const heading = Math.atan2(target.z - pose.z, target.x - pose.x)
    this.move(heading, this.speed, seconds, this.speed < 1.2 ? 'stroll' : 'walk')
  }

  private move(heading: number, speed: number, seconds: number, motion: MotionName) {
    const { pose } = this
    const turn = Math.atan2(Math.sin(heading - pose.heading), Math.cos(heading - pose.heading))
    pose.heading += turn * Math.min(seconds * TURN_SPEED, 1)
    // Nobody walks sideways: sharp turns are made almost on the spot.
    const pace = speed * Math.max(Math.cos(turn), 0.15)
    pose.x += Math.cos(pose.heading) * pace * seconds
    pose.z += Math.sin(pose.heading) * pace * seconds
    pose.motion = motion
  }

  /** The same pavement is on the other hand when walking the other way. */
  private turnBack(journey: Journey) {
    this.journey = new Journey(journey.street, !journey.forward)
    this.side = -this.side
  }

  /** Takes the pavement of the next street that is closest, instead of crossing over. */
  private keepSide(journey: Journey) {
    const distance = () => {
      const { x, z } = journey.position(this.offsetOn(journey.street, journey.forward), LOOK_AHEAD)
      return Math.hypot(x - this.pose.x, z - this.pose.z)
    }
    const here = distance()
    this.side = -this.side
    if (distance() > here) this.side = -this.side
  }

  private giveUpWhenStuck(seconds: number) {
    if (this.standing) return
    const isStuck = this.pose.travelled < SLOWEST_PROGRESS * seconds
    this.stuckFor = isStuck ? this.stuckFor + seconds : Math.max(this.stuckFor - seconds, 0)
    if (this.stuckFor < PATIENCE_SECONDS) return
    this.stuckFor = 0
    if (this.journey) this.turnBackWhereStanding(this.journey)
  }

  private turnBackWhereStanding(journey: Journey) {
    this.journey = new Journey(journey.street, !journey.forward, journey.remaining)
    this.side = -this.side
  }

  /** The way out of the path of a vehicle that is coming, if there is one. */
  private escapeFrom({ x, z, velocityX, velocityZ, radius, isOnFoot }: Hazard): number | undefined {
    const speed = Math.hypot(velocityX, velocityZ)
    if (speed < 2 || isOnFoot) return undefined
    const toX = this.pose.x - x
    const toZ = this.pose.z - z
    const ahead = (toX * velocityX + toZ * velocityZ) / speed
    const aside = (toX * velocityZ - toZ * velocityX) / speed
    if (ahead < -radius || ahead > radius + 1 + speed * DANGER_SECONDS || Math.abs(aside) > radius + 0.7) return undefined
    const side = aside >= 0 ? 1 : -1
    return Math.atan2(-velocityX * side, velocityZ * side)
  }

  private awayFromFright(seconds: number): number | undefined {
    if (!this.fright) return undefined
    this.fright.seconds -= seconds
    const { x, z, seconds: left } = this.fright
    if (left < 0) {
      this.fright = undefined
      if (!this.journey) this.standing = 'look'
    }
    return Math.atan2(this.pose.z - z, this.pose.x - x)
  }

  /** Metres to the right of the middle of the street: on a pavement if there is one, or else along the edge. */
  private offsetOn(street: Street, forward: boolean): number {
    const { width, sidewalks, deck } = street
    if (isShared(street)) return (this.side * width) / 2.6
    const [onRight, onLeft] = forward ? [sidewalks.right, sidewalks.left] : [sidewalks.left, sidewalks.right]
    const wanted = this.side > 0 ? 1 : -1
    const side = (wanted > 0 ? onRight : onLeft) > 0 ? wanted : -wanted
    const sidewalk = side > 0 ? onRight : onLeft
    if (sidewalk === 0 || deck) return wanted * (width / 2 - FROM_EDGE)
    return side * (width / 2 + Math.min(Math.max(sidewalk * (0.35 + Math.abs(this.side) * 0.35), FROM_TREES), sidewalk - RADIUS))
  }
}

/** Nobody walks along a fast road without a pavement. */
export function isWalkable(street: Street): boolean {
  const { footfall, needsPavement } = STREET_RULES[street.kind]
  return footfall > 0 && (!needsPavement || street.sidewalks.left + street.sidewalks.right > 0)
}
