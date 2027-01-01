import type { Pose } from '../people/figures.ts'
import { NUMBERS_PER_POSE, writeMoment } from '../people/motion-player.ts'
import type { MotionName, MotionRecord } from '../people/people-file.ts'
import { type BodyPose, faceWorld } from './body-pose.ts'
import { PART } from './body-parts.ts'
import type { Ground } from './contacts.ts'
import { LimpBody } from './limp-body.ts'
import type { StrikingVehicle } from './striking-vehicle.ts'

const SHORTEST_REST = 1.2
const LONGEST_REST = 6
/** More seconds on the ground for every metre per second of the hit. */
const REST_PER_SPEED = 0.22
/** Whoever is still rolling, or under a vehicle that stands still, gets up by then anyway. */
const LONGEST_FALL = 14
const EASE_SECONDS = 0.4
/** How far ahead of where they lay people end up standing. */
const STANDS_AHEAD = { riseFromFront: 0, riseFromBack: 0.45 }

interface Rising {
  motion: keyof typeof STANDS_AHEAD
  from: Float32Array
  seconds: number
}

/** One person's fall, from the hit until they stand again. */
export class Fall {
  isOver = false
  private readonly body: LimpBody
  private readonly pose: Pose
  private readonly bones: BodyPose
  private readonly motions: Record<MotionName, MotionRecord>
  private readonly footing: Ground['footing']
  private readonly limbs = new Float32Array(NUMBERS_PER_POSE)
  private seconds = 0
  private resting = 0
  private groundHeight = 0
  private rising: Rising | undefined

  /** `limbs` are the ones the person had when they were hit. */
  constructor(pose: Pose, limbs: Float32Array, bones: BodyPose, motions: Record<MotionName, MotionRecord>, ground: Ground) {
    this.pose = pose
    this.bones = bones
    this.motions = motions
    this.footing = ground.footing
    this.body = new LimpBody(bones.partsOf(limbs, pose, pose.limbs ? Math.PI / 2 : pose.heading), bones.standingParts(pose.size), pose.size, ground)
    pose.limbs = this.limbs
    this.draw()
  }

  /** Throws the limbs about, as a blow at this speed does. */
  flail(velocityX: number, velocityZ: number) {
    this.body.flail(velocityX, velocityZ)
  }

  /** Throws the whole body. */
  throw(velocityX: number, velocityZ: number) {
    this.body.move(velocityX, velocityZ)
    this.body.flail(velocityX, velocityZ)
  }

  get isGettingUp(): boolean {
    return this.rising !== undefined
  }

  update(seconds: number, vehicles: StrikingVehicle[]) {
    if (this.rising) return this.rise(this.rising, seconds)
    this.seconds += seconds
    this.body.update(seconds, vehicles)
    this.draw()
    this.resting = this.body.isStill ? this.resting + seconds : 0
    const { contacts, x, y, z } = this.body
    const enough = Math.min(LONGEST_REST, SHORTEST_REST + contacts.impact * REST_PER_SPEED)
    const isTired = this.seconds > LONGEST_FALL
    if (this.resting <= enough && !isTired) return
    const isHeldDown = vehicles.some((vehicle) => (vehicle.isMoving ? this.body.isTouchedBy(vehicle) || vehicle.covers(x, y, z, 0.3) : !isTired && vehicle.covers(x, y, z, 0)))
    if (!isHeldDown) this.startRising()
  }

  private draw() {
    const { x, y, z } = this.body
    this.groundHeight = this.footing.heightAt(x, z, y)
    Object.assign(this.pose, { x, z, y: this.groundHeight, travelled: 0 })
    this.bones.write(this.body.points, this.pose, this.limbs)
  }

  private startRising() {
    const { points, isFaceDown, x, z } = this.body
    const neck = PART.NECK * 3
    const toHead = Math.atan2(points[neck + 2] - z, points[neck] - x)
    this.pose.heading = isFaceDown ? toHead : toHead + Math.PI
    this.rising = { motion: isFaceDown ? 'riseFromFront' : 'riseFromBack', from: this.limbs.slice(), seconds: 0 }
  }

  private rise(rising: Rising, seconds: number) {
    rising.seconds += seconds
    const motion = this.motions[rising.motion]
    const at = rising.seconds / motion.length
    if (at >= 1) return this.stand(rising)
    writeMoment(motion, at, this.limbs)
    faceWorld(this.limbs, this.pose.heading)
    const t = Math.min(rising.seconds / EASE_SECONDS, 1)
    if (t < 1) this.bones.blend(this.limbs, rising.from, 1 - t * t * (3 - 2 * t))
    this.pose.y = this.groundHeight
    this.pose.y += this.depthOfLowestPart()
  }

  /** Halfway between lying and getting up, a hand can go under the ground. */
  private depthOfLowestPart(): number {
    const parts = this.bones.partsOf(this.limbs, this.pose, Math.PI / 2)
    let lowest = this.pose.y
    for (let o = 1; o < parts.length; o += 3) lowest = Math.min(lowest, parts[o])
    return this.pose.y - lowest
  }

  private stand({ motion }: Rising) {
    const { pose } = this
    const ahead = STANDS_AHEAD[motion] * pose.size
    pose.x += Math.cos(pose.heading) * ahead
    pose.z += Math.sin(pose.heading) * ahead
    pose.y = this.groundHeight
    pose.limbs = undefined
    pose.motion = 'idle'
    this.isOver = true
  }
}
