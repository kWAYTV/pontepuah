import { ABOVE_SPINE, FOOT, LEG, LEGS, PART as P, type Points, SHIN } from './body-parts.ts'
import { anglesOf, createFrame, directionAt, type Frame, pelvisFrame, pointUp, turnLimb, turnOver } from './limb-frames.ts'

/** Bones and the trunk keep their length. */
const BONES = [
  [P.HIP_L, P.HIP_R], [P.HIP_L, P.SPINE], [P.HIP_R, P.SPINE], [P.SPINE, P.NECK], [P.SPINE, P.SHOULDER_L],
  [P.SPINE, P.SHOULDER_R], [P.NECK, P.SHOULDER_L], [P.NECK, P.SHOULDER_R], [P.SHOULDER_L, P.SHOULDER_R], [P.NECK, P.HEAD],
  [P.SHOULDER_L, P.ELBOW_L], [P.ELBOW_L, P.WRIST_L], [P.SHOULDER_R, P.ELBOW_R], [P.ELBOW_R, P.WRIST_R], [P.HIP_L, P.KNEE_L],
  [P.KNEE_L, P.ANKLE_L], [P.HIP_R, P.KNEE_R], [P.KNEE_R, P.ANKLE_R], [P.ANKLE_L, P.TOE_L], [P.ANKLE_R, P.TOE_R],
]
/** Distances that can change, from and to a part of what they are when standing. */
const RANGES = [
  [P.HIP_L, P.SHOULDER_L, 0.8, 1.06], [P.HIP_R, P.SHOULDER_R, 0.8, 1.06], [P.HIP_L, P.SHOULDER_R, 0.84, 1.06],
  [P.HIP_R, P.SHOULDER_L, 0.84, 1.06], [P.SHOULDER_L, P.WRIST_L, 0.3, 1], [P.SHOULDER_R, P.WRIST_R, 0.3, 1],
  [P.HIP_L, P.ANKLE_L, 0.42, 1], [P.HIP_R, P.ANKLE_R, 0.42, 1], [P.KNEE_L, P.TOE_L, 0.86, 1.1], [P.KNEE_R, P.TOE_R, 0.86, 1.1],
  [P.SPINE, P.HEAD, 0.86, 1.02], [P.SHOULDER_L, P.HEAD, 0.78, 1.15], [P.SHOULDER_R, P.HEAD, 0.78, 1.15],
  [P.KNEE_L, P.KNEE_R, 0.6, 4], [P.ANKLE_L, P.ANKLE_R, 0.5, 6],
]
/** How much of what a joint went too far is taken back each time. */
const STIFFNESS = 0.5
const SPINE_LIMITS = { front: [-0.35, 1.15], side: [-0.45, 0.45] }
const HIP_LIMITS = { front: [-0.35, 2], side: [-0.25, 0.85] }
const KNEE_TWIST = 0.35
const FOOT_LIMITS = { front: [0.1, 1.75], side: 0.3 }
const TRUNK_THICKNESS = 1.083

const [pelvis, upside, thigh, shin] = [createFrame(), createFrame(), createFrame(), createFrame()]
const [from, to] = [new Float64Array(3), new Float64Array(3)]
const angles = new Float64Array(2)

/** Keeps the parts of one body together, and its joints from bending the wrong way. */
export class Joints {
  private readonly links: { a: number; b: number; shortest: number; longest: number }[]

  /** `standing` has the parts of the same body when it stands straight. */
  constructor(standing: Points) {
    const distance = (a: number, b: number) =>
      Math.hypot(standing[a * 3] - standing[b * 3], standing[a * 3 + 1] - standing[b * 3 + 1], standing[a * 3 + 2] - standing[b * 3 + 2])
    this.links = [
      ...BONES.map(([a, b]) => ({ a, b, shortest: distance(a, b), longest: distance(a, b) })),
      ...RANGES.map(([a, b, low, high]) => ({ a, b, shortest: distance(a, b) * low, longest: distance(a, b) * high })),
    ]
  }

  hold(points: Points, lightness: Float64Array, radii: Float64Array, isOnGround: (part: number) => boolean) {
    for (const { a, b, shortest, longest } of this.links) fit(points, lightness, a, b, shortest, longest)
    limitSpine(points, lightness)
    LEGS.forEach((leg, i) => limitLeg(points, lightness, leg, i, isOnGround(leg.toe) || isOnGround(leg.end)))
    keepArmsOut(points, radii)
  }
}

function fit(points: Points, lightness: Float64Array, a: number, b: number, shortest: number, longest: number) {
  const [oa, ob] = [a * 3, b * 3]
  const [dx, dy, dz] = [points[ob] - points[oa], points[ob + 1] - points[oa + 1], points[ob + 2] - points[oa + 2]]
  const distance = Math.sqrt(dx * dx + dy * dy + dz * dz)
  const wanted = Math.min(Math.max(distance, shortest), longest)
  if (distance < 1e-9 || wanted === distance) return
  const share = (distance - wanted) / (distance * (lightness[a] + lightness[b]))
  points[oa] += dx * share * lightness[a]
  points[oa + 1] += dy * share * lightness[a]
  points[oa + 2] += dz * share * lightness[a]
  points[ob] -= dx * share * lightness[b]
  points[ob + 1] -= dy * share * lightness[b]
  points[ob + 2] -= dz * share * lightness[b]
}

function limitSpine(points: Points, lightness: Float64Array) {
  turnOver(upside, pelvisFrame(pelvis, points))
  limitLimb(points, lightness, upside, 1, P.SPINE, P.NECK, ABOVE_SPINE, SPINE_LIMITS)
}

function limitLeg(points: Points, lightness: Float64Array, { root, middle, end, toe, outward }: (typeof LEGS)[number], i: number, isFootDown: boolean) {
  limitLimb(points, lightness, pelvis, outward, root, middle, LEG[i], HIP_LIMITS)
  // Knees only bend backwards.
  readDirection(points, root, middle, from)
  pointUp(thigh, -from[0], -from[1], -from[2], pelvis[0], pelvis[1], pelvis[2])
  readDirection(points, middle, end, from)
  const aside = dot(from, thigh, 0)
  const up = dot(from, thigh, 3)
  const front = dot(from, thigh, 6)
  if (Math.abs(aside) > KNEE_TWIST || front > 0) {
    combine(thigh, Math.max(-KNEE_TWIST, Math.min(KNEE_TWIST, aside)), up, Math.min(front, 0), to)
    const length = Math.hypot(to[0], to[1], to[2])
    if (length > 1e-6) {
      for (let axis = 0; axis < 3; axis++) to[axis] /= length
      turnLimb(points, lightness, SHIN[i], middle, from, to, STIFFNESS)
      readDirection(points, middle, end, from)
    }
  }
  if (isFootDown) return
  pointUp(shin, -from[0], -from[1], -from[2], thigh[0], thigh[1], thigh[2])
  readDirection(points, end, toe, from)
  const pitch = Math.atan2(-dot(from, shin, 3), dot(from, shin, 6))
  const twist = dot(from, shin, 0)
  const limitedPitch = Math.max(FOOT_LIMITS.front[0], Math.min(FOOT_LIMITS.front[1], pitch))
  const limitedTwist = Math.max(-FOOT_LIMITS.side, Math.min(FOOT_LIMITS.side, twist))
  if (limitedPitch === pitch && limitedTwist === twist) return
  const rest = Math.sqrt(1 - limitedTwist * limitedTwist)
  combine(shin, limitedTwist, -Math.sin(limitedPitch) * rest, Math.cos(limitedPitch) * rest, to)
  turnLimb(points, lightness, FOOT[i], end, from, to, STIFFNESS)
}

function limitLimb(points: Points, lightness: Float64Array, frame: Frame, outward: number, a: number, b: number, parts: readonly number[], { front, side }: { front: number[]; side: number[] }) {
  readDirection(points, a, b, from)
  anglesOf(frame, from[0], from[1], from[2], outward, angles)
  const toFront = Math.max(front[0], Math.min(front[1], angles[0]))
  const toSide = Math.max(side[0], Math.min(side[1], angles[1]))
  if (toFront === angles[0] && toSide === angles[1]) return
  directionAt(frame, toFront, toSide, outward, to)
  turnLimb(points, lightness, parts, a, from, to, STIFFNESS)
}

/** The trunk is as thick as a capsule from the hips to the neck. */
function keepArmsOut(points: Points, radii: Float64Array) {
  const [left, right, neck] = [P.HIP_L * 3, P.HIP_R * 3, P.NECK * 3]
  const hipX = (points[left] + points[right]) / 2
  const hipY = (points[left + 1] + points[right + 1]) / 2
  const hipZ = (points[left + 2] + points[right + 2]) / 2
  const [trunkX, trunkY, trunkZ] = [points[neck] - hipX, points[neck + 1] - hipY, points[neck + 2] - hipZ]
  const lengthSquared = trunkX * trunkX + trunkY * trunkY + trunkZ * trunkZ
  for (const part of [P.ELBOW_L, P.ELBOW_R, P.WRIST_L, P.WRIST_R]) {
    const o = part * 3
    const along = ((points[o] - hipX) * trunkX + (points[o + 1] - hipY) * trunkY + (points[o + 2] - hipZ) * trunkZ) / lengthSquared
    const t = Math.max(0, Math.min(1, along))
    const x = points[o] - hipX - trunkX * t
    const y = points[o + 1] - hipY - trunkY * t
    const z = points[o + 2] - hipZ - trunkZ * t
    const distance = Math.sqrt(x * x + y * y + z * z)
    const room = TRUNK_THICKNESS * radii[P.SPINE] + radii[part]
    if (distance >= room || distance < 1e-6) continue
    const push = (room - distance) / distance
    points[o] += x * push
    points[o + 1] += y * push
    points[o + 2] += z * push
  }
}

function readDirection(points: Points, a: number, b: number, out: Float64Array) {
  const [oa, ob] = [a * 3, b * 3]
  for (let axis = 0; axis < 3; axis++) out[axis] = points[ob + axis] - points[oa + axis]
  const length = Math.hypot(out[0], out[1], out[2]) || 1
  for (let axis = 0; axis < 3; axis++) out[axis] /= length
}

function dot(direction: Float64Array, frame: Frame, axis: number): number {
  return direction[0] * frame[axis] + direction[1] * frame[axis + 1] + direction[2] * frame[axis + 2]
}

function combine(frame: Frame, left: number, up: number, front: number, out: Float64Array) {
  for (let axis = 0; axis < 3; axis++) out[axis] = left * frame[axis] + up * frame[3 + axis] + front * frame[6 + axis]
}
