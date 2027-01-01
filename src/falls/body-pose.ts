import { Matrix4, Quaternion, Vector3 } from 'three'
import { NUMBERS_PER_BONE } from '../people/motion-player.ts'
import { ARMS, LEGS, PART, PARTS, type Points } from './body-parts.ts'

/** The bones of a person, in the order of the people file. */
const BONE = {
  PELVIS: 0, CHEST: 1, HEAD: 2, UPPER_ARM_L: 3, FOREARM_L: 4, UPPER_ARM_R: 5, FOREARM_R: 6, THIGH_L: 7, SHIN_L: 8,
  FOOT_L: 9, TOE_L: 10, THIGH_R: 11, SHIN_R: 12, FOOT_R: 13, TOE_R: 14, HAND_L: 15, HAND_R: 16,
} as const
const BONES = 17

/** The bone that carries each part of a falling body, and the joint where the part is. The head is measured apart. */
const CARRIERS: [part: number, bone: number, joint: number][] = [
  [PART.HIP_L, BONE.THIGH_L, BONE.THIGH_L], [PART.HIP_R, BONE.THIGH_R, BONE.THIGH_R], [PART.SPINE, BONE.CHEST, BONE.CHEST],
  [PART.NECK, BONE.HEAD, BONE.HEAD], [PART.HEAD, BONE.HEAD, BONE.HEAD],
  [PART.SHOULDER_L, BONE.UPPER_ARM_L, BONE.UPPER_ARM_L], [PART.SHOULDER_R, BONE.UPPER_ARM_R, BONE.UPPER_ARM_R],
  [PART.ELBOW_L, BONE.FOREARM_L, BONE.FOREARM_L], [PART.ELBOW_R, BONE.FOREARM_R, BONE.FOREARM_R],
  [PART.WRIST_L, BONE.FOREARM_L, BONE.HAND_L], [PART.WRIST_R, BONE.FOREARM_R, BONE.HAND_R],
  [PART.KNEE_L, BONE.SHIN_L, BONE.SHIN_L], [PART.KNEE_R, BONE.SHIN_R, BONE.SHIN_R],
  [PART.ANKLE_L, BONE.FOOT_L, BONE.FOOT_L], [PART.ANKLE_R, BONE.FOOT_R, BONE.FOOT_R],
  [PART.TOE_L, BONE.TOE_L, BONE.TOE_L], [PART.TOE_R, BONE.TOE_R, BONE.TOE_R],
]
const ARM_BONES = [[BONE.UPPER_ARM_L, BONE.FOREARM_L, BONE.HAND_L], [BONE.UPPER_ARM_R, BONE.FOREARM_R, BONE.HAND_R]]
const LEG_BONES = [[BONE.THIGH_L, BONE.SHIN_L, BONE.FOOT_L, BONE.TOE_L], [BONE.THIGH_R, BONE.SHIN_R, BONE.FOOT_R, BONE.TOE_R]]
const MIDDLE_OF_HEAD = 1.63
/** How much a straight limb already faces the front of the body. */
const STRAIGHT = 0.08

const UP = new Vector3(0, 1, 0)
const LEFT = new Vector3(1, 0, 0)
const turn = new Quaternion()
const other = new Quaternion()
const axes = new Matrix4()
const [axisX, axisY, axisZ] = [new Vector3(), new Vector3(), new Vector3()]
const [point, joint] = [new Vector3(), new Vector3()]

export interface Stance {
  x: number
  y: number
  z: number
  size: number
}

/** Goes between the turns of the bones, which are what is drawn, and the parts of a falling body, which are what moves. */
export class BodyPose {
  /** The parts of someone who stands straight, for a size of 1. */
  private readonly standing: Points
  private readonly joints: Vector3[]
  /** What each bone is turned by when standing, as `frames` finds it. */
  private readonly rest: Quaternion[]
  private readonly pelvisFromHips: Vector3

  constructor(joints: number[]) {
    this.joints = Array.from({ length: BONES }, (_, bone) => new Vector3().fromArray(joints, bone * 3))
    this.standing = new Float64Array(PARTS * 3)
    for (const [part, , at] of CARRIERS) this.partAt(part, at).toArray(this.standing, part * 3)
    this.rest = frames(this.standing).map((frame) => frame.invert())
    this.pelvisFromHips = this.joints[BONE.PELVIS].clone().sub(partOf(this.standing, PART.HIP_L).add(partOf(this.standing, PART.HIP_R)).multiplyScalar(0.5))
  }

  standingParts(size: number): Points {
    return this.standing.map((metres) => metres * size)
  }

  /** Where the parts of someone are in the world. `heading` is only for limbs that follow a motion. */
  partsOf(limbs: Float32Array, { x, y, z, size }: Stance, heading: number): Points {
    const parts = new Float64Array(PARTS * 3)
    const facing = new Quaternion().setFromAxisAngle(UP, Math.PI / 2 - heading)
    for (const [part, bone, at] of CARRIERS) {
      const o = bone * NUMBERS_PER_BONE
      this.partAt(part, at).applyQuaternion(turn.fromArray(limbs, o).normalize())
      point.add(joint.fromArray(limbs, o + 4)).applyQuaternion(facing).multiplyScalar(size)
      parts.set([point.x + x, point.y + y, point.z + z], part * 3)
    }
    return parts
  }

  /** Turns the bones so that they go through the parts, seen from a stance. */
  write(parts: Points, { x, y, z, size }: Stance, limbs: Float32Array) {
    const local = parts.map((value, i) => (value - [x, y, z][i % 3]) / size)
    const turns = frames(local).map((frame, bone) => frame.multiply(this.rest[bone]))
    const put = (bone: number, place: Vector3) => this.writeBone(limbs, bone, turns[bone], place)
    const hips = partOf(local, PART.HIP_L).add(partOf(local, PART.HIP_R)).multiplyScalar(0.5)
    put(BONE.PELVIS, hips.add(joint.copy(this.pelvisFromHips).applyQuaternion(turns[BONE.PELVIS])))
    put(BONE.CHEST, partOf(local, PART.SPINE))
    put(BONE.HEAD, partOf(local, PART.NECK))
    ARMS.forEach(({ root, middle, end }, side) => [root, middle, end].forEach((part, i) => put(ARM_BONES[side][i], partOf(local, part))))
    LEGS.forEach(({ root, middle, end, toe }, side) => [root, middle, end, toe].forEach((part, i) => put(LEG_BONES[side][i], partOf(local, part))))
  }

  /** Moves limbs towards another pose: `share` is 0 for the pose they have and 1 for the other. */
  blend(limbs: Float32Array, towards: Float32Array, share: number) {
    for (let bone = 0; bone < BONES; bone++) {
      const o = bone * NUMBERS_PER_BONE
      const here = this.jointOf(limbs, bone, turn)
      here.lerp(this.jointOf(towards, bone, other), share)
      this.writeBone(limbs, bone, turn.slerp(other, share), here)
      limbs[o + 7] = 0
    }
  }

  private jointOf(limbs: Float32Array, bone: number, read: Quaternion): Vector3 {
    const o = bone * NUMBERS_PER_BONE
    read.fromArray(limbs, o).normalize()
    return this.joints[bone].clone().applyQuaternion(read).add(joint.fromArray(limbs, o + 4))
  }

  private writeBone(limbs: Float32Array, bone: number, turned: Quaternion, place: Vector3) {
    const o = bone * NUMBERS_PER_BONE
    turned.toArray(limbs, o)
    place.clone().sub(joint.copy(this.joints[bone]).applyQuaternion(turned)).toArray(limbs, o + 4)
  }

  private partAt(part: number, at: number): Vector3 {
    return part === PART.HEAD ? point.set(0, MIDDLE_OF_HEAD, 0) : point.copy(this.joints[at])
  }
}

/** Turns limbs that follow a motion like the world, as someone who falls or gets up needs them. */
export function faceWorld(limbs: Float32Array, heading: number) {
  const facing = new Quaternion().setFromAxisAngle(UP, Math.PI / 2 - heading)
  for (let o = 0; o < limbs.length; o += NUMBERS_PER_BONE) {
    turn.fromArray(limbs, o).premultiply(facing).toArray(limbs, o)
    point.fromArray(limbs, o + 4).applyQuaternion(facing).toArray(limbs, o + 4)
  }
}

/** The turn of each bone: its top towards the joint before it, and its front where the limb bends. */
function frames(parts: Points): Quaternion[] {
  const at = (part: number) => partOf(parts, part)
  const found: Quaternion[] = []
  const hips = at(PART.HIP_L).add(at(PART.HIP_R)).multiplyScalar(0.5)
  const spine = at(PART.SPINE)
  const neck = at(PART.NECK)
  const trunk = spine.clone().sub(hips)
  const pelvisFront = at(PART.HIP_L).sub(at(PART.HIP_R)).cross(trunk)
  const shoulders = at(PART.SHOULDER_L).sub(at(PART.SHOULDER_R))
  const upperTrunk = neck.clone().sub(spine)
  const chestFront = shoulders.clone().cross(upperTrunk)
  const head = at(PART.HEAD).sub(neck)
  found[BONE.PELVIS] = facing(trunk, pelvisFront)
  found[BONE.CHEST] = facing(upperTrunk, chestFront)
  found[BONE.HEAD] = facing(head, shoulders.clone().cross(head))
  ARMS.forEach(({ root, middle, end }, side) => {
    const [upper, lower, hand] = ARM_BONES[side]
    const limb = limbFrames(at(root), at(middle), at(end), chestFront, 1)
    found[upper] = limb.upper
    found[lower] = limb.lower
    found[hand] = limb.lower.clone()
  })
  LEGS.forEach(({ root, middle, end, toe }, side) => {
    const [upper, lower, foot, toes] = LEG_BONES[side]
    const limb = limbFrames(at(root), at(middle), at(end), pelvisFront, -1)
    const sole = at(toe).sub(at(end))
    found[upper] = limb.upper
    found[lower] = limb.lower
    found[foot] = facing(sole.clone().cross(limb.hinge), sole)
    found[toes] = found[foot].clone()
  })
  return found
}

/** `bends` is 1 for elbows, which bend to the front, and -1 for knees. */
function limbFrames(root: Vector3, middle: Vector3, end: Vector3, bodyFront: Vector3, bends: 1 | -1) {
  const up = root.clone().sub(middle)
  const length = up.length()
  const front = end.clone().sub(middle)
  front.addScaledVector(up, -front.dot(up) / (length * length || 1)).multiplyScalar(bends)
  front.addScaledVector(bodyFront, (STRAIGHT * length) / (bodyFront.length() || 1))
  const upper = facing(up, front)
  const hinge = LEFT.clone().applyQuaternion(upper)
  const lowerUp = middle.clone().sub(end)
  return { upper, hinge, lower: facing(lowerUp, hinge.clone().cross(lowerUp)) }
}

function facing(up: Vector3, front: Vector3): Quaternion {
  axisY.copy(up).normalize()
  axisZ.copy(front).addScaledVector(axisY, -front.dot(axisY))
  if (axisZ.lengthSq() < 1e-8) axisZ.set(0, 0, 1).addScaledVector(axisY, -axisY.z)
  axisZ.normalize()
  return new Quaternion().setFromRotationMatrix(axes.makeBasis(axisX.crossVectors(axisY, axisZ), axisY, axisZ))
}

function partOf(parts: Points, part: number): Vector3 {
  return new Vector3().fromArray(parts, part * 3)
}
