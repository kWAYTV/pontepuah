import { ABOVE_SPINE, ARM, ARMS, FOOT, FOREARM, LEG, LEGS, PART, type Points, SHIN } from './body-parts.ts'
import { anglesOf, chestFrame, createFrame, directionAt, type Frame, pelvisFrame, pointUp, turnLimb, turnOver } from './limb-frames.ts'

type Limits = [lowest: number, highest: number]
interface Joint {
  /** Where it rests: raised to the front and to the side. */
  relaxed: [number, number]
  front: Limits
  side: Limits
}

const FREE: Limits = [-Infinity, Infinity]
/** Even limp, every joint is pulled gently towards the posture of a body that floats. */
const SPINE: Joint = { relaxed: [0.12, 0], front: [-0.35, 1.15], side: [-0.45, 0.45] }
const NECK: Joint = { relaxed: [0.4, 0], front: FREE, side: FREE }
const SHOULDER: Joint = { relaxed: [0.63, 0.42], front: FREE, side: FREE }
const ELBOW: Joint = { relaxed: [1.4, 0], front: FREE, side: FREE }
const HIP: Joint = { relaxed: [0.9, 0.12], front: [-0.35, 2], side: [-0.25, 0.85] }
const KNEE: Joint = { relaxed: [-0.82, 0], front: [-2.27, 0], side: [-0.36, 0.36] }
const ANKLE: Joint = { relaxed: [0.78, 0], front: [-0.18, 1.47], side: [-0.3, 0.3] }
const JOINTS = 12

const PULL = 14
const RESISTANCE = 3
/** Close to its limit a joint gets stiffer, instead of stopping dead. */
const SOFT_ZONE = 0.3
const SOFT_PULL = 1600
const SOFT_RESISTANCE = 45
const LARGEST_TURN = 0.2

const [pelvis, chest, limb, upside] = [createFrame(), createFrame(), createFrame(), createFrame()]
const [from, to] = [new Float64Array(3), new Float64Array(3)]
const angles = new Float64Array(2)

/** What keeps a limp body from folding like a rope. */
export class Muscles {
  private readonly last = new Float64Array(JOINTS * 2)
  private isReady = false

  forget() {
    this.isReady = false
  }

  /** `isOnGround` tells which feet rest on the ground, which decides their angle. */
  pull(points: Points, lightness: Float64Array, seconds: number, isOnGround: (part: number) => boolean) {
    const time = this.isReady ? seconds : 0
    this.isReady = true
    let joint = 0
    const turn = (frame: Frame, outward: number, a: number, b: number, parts: readonly number[], spec: Joint, isHeld = false) =>
      this.turnJoint(points, lightness, isHeld ? 0 : time, joint++, frame, outward, a, b, parts, spec)
    turn(turnOver(upside, pelvisFrame(pelvis, points)), 1, PART.SPINE, PART.NECK, ABOVE_SPINE, SPINE)
    chestFrame(chest, points)
    turn(turnOver(upside, chest), 1, PART.NECK, PART.HEAD, [PART.HEAD], NECK)
    ARMS.forEach(({ root, middle, end, outward }, i) => {
      turn(chest, outward, root, middle, ARM[i], SHOULDER)
      alongBone(limb, points, root, middle, chest)
      turn(limb, outward, middle, end, FOREARM[i], ELBOW)
    })
    pelvisFrame(pelvis, points)
    LEGS.forEach(({ root, middle, end, toe, outward }, i) => {
      turn(pelvis, outward, root, middle, LEG[i], HIP)
      alongBone(limb, points, root, middle, pelvis)
      turn(limb, outward, middle, end, SHIN[i], KNEE)
      alongBone(limb, points, middle, end, limb)
      turn(limb, outward, end, toe, FOOT[i], ANKLE, isOnGround(toe) || isOnGround(end))
    })
  }

  private turnJoint(points: Points, lightness: Float64Array, seconds: number, joint: number, frame: Frame, outward: number, a: number, b: number, parts: readonly number[], spec: Joint) {
    const [oa, ob] = [a * 3, b * 3]
    for (let axis = 0; axis < 3; axis++) from[axis] = points[ob + axis] - points[oa + axis]
    const length = Math.hypot(from[0], from[1], from[2]) || 1
    for (let axis = 0; axis < 3; axis++) from[axis] /= length
    anglesOf(frame, from[0], from[1], from[2], outward, angles)
    const [front, side] = angles
    const [lastFront, lastSide] = [this.last[joint * 2], this.last[joint * 2 + 1]]
    this.last[joint * 2] = front
    this.last[joint * 2 + 1] = side
    if (seconds === 0) return
    const toFront = front + pullOn(front, wrap(front - lastFront), spec.relaxed[0], spec.front, seconds)
    const toSide = side + pullOn(side, side - lastSide, spec.relaxed[1], spec.side, seconds)
    directionAt(frame, toFront, toSide, outward, to)
    turnLimb(points, lightness, parts, a, from, to, 1)
  }
}

/** A frame whose up goes from the end of a bone to its start. */
function alongBone(out: Frame, points: Points, start: number, end: number, parent: Frame) {
  const [a, b] = [start * 3, end * 3]
  pointUp(out, points[a] - points[b], points[a + 1] - points[b + 1], points[a + 2] - points[b + 2], parent[0], parent[1], parent[2])
}

function pullOn(angle: number, moved: number, relaxed: number, [lowest, highest]: Limits, seconds: number): number {
  let turn = (wrap(relaxed - angle) * PULL * seconds - moved * RESISTANCE) * seconds
  const zone = Math.min(SOFT_ZONE, (highest - lowest) / 3)
  const over = angle - (highest - zone)
  if (over > 0) turn -= soften(over, zone, Math.max(0, moved), seconds)
  const under = lowest + zone - angle
  if (under > 0) turn += soften(under, zone, Math.max(0, -moved), seconds)
  return Math.max(-LARGEST_TURN, Math.min(LARGEST_TURN, turn))
}

function soften(past: number, zone: number, approach: number, seconds: number): number {
  const t = Math.min(1, past / zone)
  return past * t * SOFT_PULL * seconds * seconds + approach * Math.min(1, t * SOFT_RESISTANCE * seconds)
}

function wrap(angle: number): number {
  return angle - Math.round(angle / (Math.PI * 2)) * Math.PI * 2
}
