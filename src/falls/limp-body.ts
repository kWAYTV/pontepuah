import { MASSES, PART, PARTS, type Points, RADII } from './body-parts.ts'
import { Contacts, type Ground } from './contacts.ts'
import { Joints } from './joints.ts'
import { chestFrame, createFrame } from './limb-frames.ts'
import { Muscles } from './muscles.ts'
import type { StrikingVehicle } from './striking-vehicle.ts'

const GRAVITY = 9.81
const STEP_SECONDS = 1 / 120
const ROUNDS = 4
const AIR = 0.999
/** How fast the limbs stop moving against the rest of the body, in the air and on the ground. */
const DAMPING = 2.5
const DAMPING_LYING = 9
const LYING_PARTS = 8
const FASTEST_LIMB = 14
const STILL_SPEED = 0.12
const STILL_SECONDS = 0.6
const SETTLED_DISTANCE = 0.05
const SETTLED_SECONDS = 0.8
const NEAR = 4
const TYPICAL_KILOS = 75

const chest = createFrame()

/** Someone who has been knocked down, until they come to rest. */
export class LimpBody {
  readonly points: Points
  readonly contacts: Contacts
  isStill = false
  private readonly velocities: Points
  private readonly before: Points
  private readonly lightness = new Float64Array(PARTS)
  private readonly radii: Float64Array
  private readonly joints: Joints
  private readonly muscles = new Muscles()
  private stillFor = 0
  private settledAt = { x: 0, y: 0, z: 0, since: 0 }

  /** `standing` is the same body standing straight, which says how long its bones are. `size` is 1 for 1.75 m. */
  constructor(points: Points, standing: Points, size: number, ground: Ground) {
    this.points = points
    this.velocities = new Float64Array(points.length)
    this.before = points.slice()
    this.joints = new Joints(standing)
    this.contacts = new Contacts(ground)
    const total = MASSES.reduce((sum, mass) => sum + mass, 0)
    MASSES.forEach((mass, part) => (this.lightness[part] = total / (mass * TYPICAL_KILOS * size ** 3)))
    this.radii = Float64Array.from(RADII, (radius) => radius * size)
  }

  get x(): number {
    return (this.points[PART.HIP_L * 3] + this.points[PART.HIP_R * 3]) / 2
  }

  get y(): number {
    return (this.points[PART.HIP_L * 3 + 1] + this.points[PART.HIP_R * 3 + 1]) / 2
  }

  get z(): number {
    return (this.points[PART.HIP_L * 3 + 2] + this.points[PART.HIP_R * 3 + 2]) / 2
  }

  get isFaceDown(): boolean {
    return chestFrame(chest, this.points)[7] < 0
  }

  move(velocityX: number, velocityZ: number) {
    for (let o = 0; o < this.velocities.length; o += 3) {
      this.velocities[o] += velocityX
      this.velocities[o + 2] += velocityZ
    }
    this.wake()
  }

  /** A blow low on the body: it sweeps the legs along and throws the arms back, each a little differently. */
  flail(velocityX: number, velocityZ: number) {
    const sum = [0, 0, 0]
    const add = (part: number, x: number, y: number, z: number) => {
      ;[x, y, z].forEach((value, axis) => {
        this.velocities[part * 3 + axis] += value
        sum[axis] += value / this.lightness[part]
      })
    }
    const speed = Math.hypot(velocityX, velocityZ)
    for (const [elbow, wrist, knee, ankle, toe] of SIDES) {
      const arm = 0.35 * (0.5 + Math.random() * 0.8)
      const leg = 0.3 * (0.6 + Math.random() * 0.6)
      add(elbow, -velocityX * arm * 0.5, speed * arm * 0.4, -velocityZ * arm * 0.5)
      add(wrist, -velocityX * arm, speed * arm * 0.8, -velocityZ * arm)
      add(knee, velocityX * leg * 0.5, 0, velocityZ * leg * 0.5)
      add(ankle, velocityX * leg, speed * leg * 0.2, velocityZ * leg)
      add(toe, velocityX * leg, speed * leg * 0.2, velocityZ * leg)
    }
    // Limbs turn, and the body as a whole keeps its speed.
    const mass = this.lightness.reduce((total, lightness) => total + 1 / lightness, 0)
    for (let i = 0; i < this.velocities.length; i++) this.velocities[i] -= sum[i % 3] / mass
    this.wake()
  }

  wake() {
    if (this.isStill) this.muscles.forget()
    this.isStill = false
    this.stillFor = 0
  }

  update(seconds: number, vehicles: StrikingVehicle[]) {
    const near = vehicles.filter(({ x, z, shape }) => Math.hypot(x - this.x, z - this.z) < shape.reach + NEAR)
    if (this.isStill && near.some((vehicle) => this.isTouchedBy(vehicle))) this.wake()
    if (this.isStill) return
    const steps = Math.max(Math.ceil(seconds / STEP_SECONDS - 1e-6), 1)
    let fastest = 0
    for (let i = 0; i < steps; i++) fastest = this.step(seconds / steps, near, i / steps, (i + 1) / steps)
    this.stillFor = fastest < STILL_SPEED ? this.stillFor + seconds : 0
    if (this.stillFor > STILL_SECONDS || this.hasSettled(seconds)) {
      this.isStill = true
      this.velocities.fill(0)
    }
  }

  isTouchedBy(vehicle: StrikingVehicle): boolean {
    for (let part = 0; part < PARTS; part++) {
      const o = part * 3
      vehicle.see(this.points[o], this.points[o + 1], this.points[o + 2], 1, seen)
      if (vehicle.shape.touches(seen.along, seen.up, seen.aside, this.radii[part])) return true
    }
    return false
  }

  private step(seconds: number, vehicles: StrikingVehicle[], start: number, end: number): number {
    const { points, velocities, before, contacts, lightness } = this
    contacts.begin(points)
    before.set(points)
    for (let o = 0; o < points.length; o += 3) {
      velocities[o] *= AIR
      velocities[o + 1] -= GRAVITY * seconds
      velocities[o + 2] *= AIR
      for (let axis = 0; axis < 3; axis++) points[o + axis] += velocities[o + axis] * seconds
    }
    this.muscles.pull(points, lightness, seconds, contacts.isOnGround)
    for (let round = 1; round <= ROUNDS; round++) {
      this.joints.hold(points, lightness, this.radii, contacts.isOnGround)
      contacts.resolve(points, before, velocities, this.radii, vehicles, start, end, round === ROUNDS)
    }
    for (let part = 0; part < PARTS; part++) {
      const o = part * 3
      const [x, y, z] = [velocities[o], velocities[o + 1], velocities[o + 2]]
      for (let axis = 0; axis < 3; axis++) velocities[o + axis] = (points[o + axis] - before[o + axis]) / seconds
      contacts.slow(part, velocities, x, y, z, lightness[part])
    }
    return this.calmLimbs(seconds)
  }

  /** Limbs lose the speed they have against the rest of the body. Returns the speed of the fastest one. */
  private calmLimbs(seconds: number): number {
    const { velocities, lightness, contacts } = this
    let [x, y, z, mass] = [0, 0, 0, 0]
    for (let part = 0; part < PARTS; part++) {
      const weight = 1 / lightness[part]
      x += velocities[part * 3] * weight
      y += velocities[part * 3 + 1] * weight
      z += velocities[part * 3 + 2] * weight
      mass += weight
    }
    x /= mass
    y /= mass
    z /= mass
    const kept = Math.max(0, 1 - (contacts.partsOnGround >= LYING_PARTS ? DAMPING_LYING : DAMPING) * seconds)
    let fastest = 0
    for (let part = 0; part < PARTS; part++) {
      const o = part * 3
      const own = Math.hypot(velocities[o] - x, velocities[o + 1] - y, velocities[o + 2] - z) * kept
      const share = own > FASTEST_LIMB && !contacts.isOnVehicle(part) ? (kept * FASTEST_LIMB) / own : kept
      velocities[o] = x + (velocities[o] - x) * share
      velocities[o + 1] = y + (velocities[o + 1] - y) * share
      velocities[o + 2] = z + (velocities[o + 2] - z) * share
      fastest = Math.max(fastest, Math.hypot(velocities[o], velocities[o + 1], velocities[o + 2]))
    }
    return fastest
  }

  /** Someone who barely moves for a while is at rest, even if a hand still twitches. */
  private hasSettled(seconds: number): boolean {
    this.settledAt.since += seconds
    if (this.settledAt.since < SETTLED_SECONDS) return false
    const { x, y, z } = this
    const moved = Math.hypot(x - this.settledAt.x, y - this.settledAt.y, z - this.settledAt.z)
    this.settledAt = { x, y, z, since: 0 }
    return moved < SETTLED_DISTANCE
  }
}

const SIDES = [
  [PART.ELBOW_L, PART.WRIST_L, PART.KNEE_L, PART.ANKLE_L, PART.TOE_L],
  [PART.ELBOW_R, PART.WRIST_R, PART.KNEE_R, PART.ANKLE_R, PART.TOE_R],
]
const seen = { along: 0, up: 0, aside: 0 }
