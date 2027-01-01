import type { Scene } from 'three'
import { Falls } from '../falls/falls.ts'
import type { StrikingVehicles } from '../falls/striking-vehicles.ts'
import type { Hazard } from '../player/hazard.ts'
import { Journey } from '../streets/journey.ts'
import { STREET_RULES } from '../streets/street-rules.ts'
import type { Street } from '../streets/street.ts'
import { Figures, type Pose } from './figures.ts'
import { isWalkable, Passerby, type Surroundings } from './passerby.ts'
import type { PeopleData } from './people-file.ts'
import { separate } from './personal-space.ts'
import { randomOutfit } from './wardrobe.ts'

const FARTHEST = 95
/** Nobody turns up closer than this, except when the game starts. */
const CLOSEST_ARRIVAL = 50
const STANDING_SHARE = 0.28
const FRIEND_SHARE = 0.55
const PERSONAL_SPACE = 0.62
const FRIGHT_RADIUS = 14
/** Running faster than this into someone, in metres per second, throws them down. */
const RUN_INTO_SPEED = 6
const RUN_INTO_DISTANCE = 0.6
const PUSH_SHARE = 0.55

/** The people around the player. Whoever is left behind turns up somewhere ahead. */
export class Crowd {
  private readonly people: Passerby[]
  readonly falls: Falls
  private readonly figures: Figures
  private readonly surroundings: Surroundings
  private last = { x: Infinity, z: Infinity }
  private alone: Passerby | undefined

  constructor(scene: Scene, surroundings: Surroundings, data: PeopleData, vehicles: StrikingVehicles, size: number) {
    this.surroundings = surroundings
    this.figures = new Figures(data, size)
    this.falls = new Falls(this.figures, data, surroundings, vehicles)
    this.people = Array.from({ length: size }, () => new Passerby())
    this.people.forEach((_, i) => this.figures.dress(i, randomOutfit(data.people)))
    scene.add(this.figures)
  }

  update(seconds: number, player: Hazard) {
    const hasMovedFar = Math.hypot(player.x - this.last.x, player.z - this.last.z) > CLOSEST_ARRIVAL
    this.last = { x: player.x, z: player.z }
    for (const [i, person] of this.people.entries()) {
      if (person.isWithin(player.x, player.z, FARTHEST)) continue
      person.leave()
      this.falls.forget(i, person.pose)
      this.bringIn(person, player, hasMovedFar ? 4 : CLOSEST_ARRIVAL)
    }
    this.keepApart(player)
    this.people.forEach((person, i) => {
      if (person.isPresent) this.updatePerson(person, i, seconds, player)
    })
    const poses: (Pose | undefined)[] = this.people.map((person) => (person.isPresent ? person.pose : undefined))
    this.figures.draw(poses, seconds, player)
  }

  private updatePerson(person: Passerby, i: number, seconds: number, player: Hazard) {
    if (this.falls.update(i, person.pose, seconds)) {
      if (!this.falls.isDown(i)) person.walkOn(this.surroundings.streets)
      return
    }
    person.update(seconds, this.surroundings, player)
    this.falls.strike(i, person.pose)
    if (!this.falls.isDown(i) && isRunInto(person, player)) this.falls.knockDown(i, person.pose, player.velocityX * PUSH_SHARE, player.velocityZ * PUSH_SHARE, true)
    if (this.falls.isDown(i)) this.frighten(person)
  }

  /** Whoever sees someone fall runs away. */
  private frighten({ pose }: Passerby) {
    this.people.forEach((witness, i) => {
      if (witness.pose !== pose && witness.isWithin(pose.x, pose.z, FRIGHT_RADIUS) && !this.falls.isDown(i)) witness.takeFright(pose.x, pose.z)
    })
  }

  /** Whether someone is within `radius` of a point, for drivers to brake. */
  hasSomeoneAt(x: number, z: number, radius: number): boolean {
    return this.people.some((person) => person.isWithin(x, z, radius))
  }

  private bringIn(person: Passerby, { x, z }: Hazard, closest: number) {
    if (this.alone?.isWithin(x, z, FARTHEST) && this.alone.isStanding) {
      person.join(this.alone, this.surroundings.walls)
      this.alone = undefined
      return
    }
    const street = pickBusyStreet([...this.surroundings.streets.near(x, z, FARTHEST)].filter(isWalkable))
    if (!street) return
    const journey = new Journey(street, Math.random() < 0.5, Math.random() * street.length)
    const place = journey.position(0)
    const distance = Math.hypot(place.x - x, place.z - z)
    if (distance > FARTHEST - 5 || distance < closest) return
    person.startWalking(journey, this.surroundings)
    const canStop = street.sidewalks.left + street.sidewalks.right > 0 || street.kind === 'pedestrian'
    if (!canStop || Math.random() > STANDING_SHARE) return
    person.stopFor()
    if (Math.random() < FRIEND_SHARE) this.alone = person
  }

  private keepApart(player: Hazard) {
    for (let i = 0; i < this.people.length; i++) {
      const person = this.people[i]
      if (!person.isPresent || this.falls.isDown(i)) continue
      if (player.isOnFoot) separate(person.pose, player, player.radius + 0.35, (x, z) => person.nudge(x, z))
      for (let k = i + 1; k < this.people.length; k++) {
        const other = this.people[k]
        if (!other.isPresent || this.falls.isDown(k)) continue
        separate(person.pose, other.pose, PERSONAL_SPACE, (x, z) => {
          person.nudge(x / 2, z / 2)
          other.nudge(-x / 2, -z / 2)
        })
      }
    }
  }
}

function isRunInto({ pose }: Passerby, { x, z, velocityX, velocityZ, isOnFoot }: Hazard): boolean {
  const [dx, dz] = [pose.x - x, pose.z - z]
  return isOnFoot && Math.hypot(velocityX, velocityZ) > RUN_INTO_SPEED && Math.hypot(dx, dz) < RUN_INTO_DISTANCE && dx * velocityX + dz * velocityZ > 0
}

function pickBusyStreet(streets: Street[]): Street | undefined {
  const weights = streets.map((street) => STREET_RULES[street.kind].footfall * Math.min(street.length, 80))
  let left = Math.random() * weights.reduce((sum, weight) => sum + weight, 0)
  return streets.find((_, i) => (left -= weights[i]) < 0)
}
