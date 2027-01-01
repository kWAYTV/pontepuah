import { Matrix4, Quaternion, Vector3 } from 'three'
import type { Motion } from './motions.ts'
import { ANKLE, ARM_ANGLE, type Bone, BONES, encodePose, FOREARM, HIP_SIDE, type Joints, LEG, moveJoints, UPPER_ARM } from './skeleton.ts'

/** How people get up after a fall, from Slop New York by Mr.doob (MIT): face down with a push-up, or face up by sitting first. */
interface Rise {
  /** Where the knees go: out, up and forward. They follow the pelvis when missing. */
  knees?: [number, number, number]
  /**
   * Time, height and pitch of the pelvis, pitch of the chest and the head, height, distance ahead and spread of the hands,
   * height and distance ahead of the left and the right ankle, pitch of the feet, and how far ahead the pelvis is.
   */
  keys: number[][]
}

export const FROM_THE_FRONT: Rise = {
  keys: [
    [0, 0.135, 1.49, 1.45, 1.1, 0.08, 0.6, 0.32, 0.16, -0.8, 0.19, -0.76, 1.4, 0],
    [0.43, 0.135, 1.49, 1.45, 1.1, 0.08, 0.6, 0.32, 0.16, -0.8, 0.19, -0.76, 1.4, 0],
    [0.83, 0.4, 1.1, 1, 0.25, 0.11, 0.57, 0.3, 0.1, -0.44, 0.12, -0.5, 0.9, 0],
    [1.18, 0.65, 0.55, 0.6, 0.1, 0.62, 0.4, 0.27, 0.08, 0.15, 0.12, -0.35, 0.3, 0],
    [1.48, 0.83, 0.2, 0.3, 0.08, 0.8, 0.2, 0.25, 0.08, 0.03, 0.08, -0.03, 0, 0],
    [1.78, 0.957, 0.035, 0.05, 0.05, 0.82, 0.03, 0.23, 0.08, 0, 0.08, 0, 0, 0],
  ],
}

export const FROM_THE_BACK: Rise = {
  knees: [0.15, 0.5, 1],
  keys: [
    [0, 0.11, -1.5, -1.52, -1.4, 0.05, -0.08, 0.3, 0.08, 0.86, 0.08, 0.84, -1.2, 0],
    [0.4, 0.11, -1.5, -1.52, -1.4, 0.05, -0.08, 0.3, 0.08, 0.86, 0.08, 0.84, -1.2, 0],
    [0.85, 0.12, -1.15, -0.95, -0.55, 0.05, -0.26, 0.3, 0.08, 0.56, 0.08, 0.6, -0.35, 0],
    [1.3, 0.13, -0.3, -0.05, 0.1, 0.05, -0.2, 0.3, 0.08, 0.44, 0.08, 0.46, 0, 0],
    [1.75, 0.42, 0.75, 0.95, 0.6, 0.07, 0.42, 0.28, 0.08, 0.44, 0.08, 0.46, 0, 0.28],
    [2.2, 0.74, 0.42, 0.48, 0.25, 0.6, 0.5, 0.27, 0.08, 0.44, 0.08, 0.46, 0, 0.42],
    [2.65, 0.957, 0.035, 0.05, 0.05, 0.82, 0.48, 0.23, 0.08, 0.45, 0.08, 0.45, 0, 0.45],
  ],
}

const FRAMES_PER_SECOND = 15
const PALM = 0.07
const FOOT_LENGTH = 0.208
const RIGHT = new Vector3(1, 0, 0)
const SIDES = [['L', 1], ['R', -1]] as const

export function getUp({ keys, knees }: Rise, bind: Joints): Motion {
  const length = keys.at(-1)![0]
  const count = Math.round(length * FRAMES_PER_SECOND)
  return { length, travel: 0, poses: Array.from({ length: count + 1 }, (_, i) => poseAt(keyAt(keys, (i / count) * length), knees, bind)) }
}

function keyAt(keys: number[][], time: number): number[] {
  const next = Math.max(keys.findIndex(([at]) => at >= time), 1)
  const [a, b] = [keys[next - 1], keys[next]]
  const t = (time - a[0]) / (b[0] - a[0])
  const eased = t * t * (3 - 2 * t)
  return a.map((value, i) => value + (b[i] - value) * eased)
}

function poseAt(key: number[], knees: Rise['knees'], bind: Joints): number[] {
  const [, height, pelvisPitch, chestPitch, headPitch, handY, handZ, handX, leftY, leftZ, rightY, rightZ, footPitch, ahead] = key
  const turns = Object.fromEntries(BONES.map((bone) => [bone, new Quaternion()])) as Record<Bone, Quaternion>
  const pelvis = new Vector3(0, height, ahead)
  turns.PELVIS.setFromAxisAngle(RIGHT, pelvisPitch)
  turns.CHEST.setFromAxisAngle(RIGHT, chestPitch)
  turns.HEAD.setFromAxisAngle(RIGHT, headPitch)
  const trunk = moveJoints(bind, turns, pelvis)
  const lowestAnkle = ANKLE * Math.cos(footPitch) + FOOT_LENGTH * Math.sin(footPitch)
  for (const [name, side] of SIDES) {
    const chestFront = new Vector3(0, 0, 1).applyQuaternion(turns.CHEST)
    const arm = bend(trunk[`UPPER_ARM_${name}`], new Vector3(side * handX, handY, handZ), UPPER_ARM, FOREARM + PALM, new Vector3(side * 0.9, 0.25, -0.5), chestFront)
    const tilt = new Quaternion().setFromAxisAngle(new Vector3(0, 0, 1), -side * ARM_ANGLE)
    turns[`UPPER_ARM_${name}`] = arm.upper.multiply(tilt)
    turns[`FOREARM_${name}`] = arm.lower.multiply(tilt)
    turns[`HAND_${name}`] = turns[`FOREARM_${name}`].clone()

    const [ankleY, ankleZ] = name === 'L' ? [leftY, leftZ] : [rightY, rightZ]
    const pole = knees
      ? new Vector3(side * knees[0], knees[1], knees[2])
      : new Vector3(side * 0.45 * Math.sin(pelvisPitch), -0.2 * Math.sin(pelvisPitch), Math.cos(pelvisPitch))
    const leg = bend(trunk[`THIGH_${name}`], new Vector3(side * HIP_SIDE, Math.max(lowestAnkle, ankleY), ankleZ), LEG / 2, LEG / 2, pole, pole)
    turns[`THIGH_${name}`] = leg.upper
    turns[`SHIN_${name}`] = leg.lower
    turns[`FOOT_${name}`] = new Quaternion().setFromAxisAngle(RIGHT, footPitch)
    turns[`TOE_${name}`] = turns[`FOOT_${name}`].clone()
  }
  return encodePose(bind, turns, pelvis)
}

/** Bends a limb of two bones so that its end gets to `target`, with the joint in the middle towards `pole`. */
function bend(root: Vector3, target: Vector3, upperLength: number, lowerLength: number, pole: Vector3, front: Vector3): { upper: Quaternion; lower: Quaternion } {
  const reach = target.clone().sub(root)
  const distance = Math.min(Math.max(reach.length(), Math.abs(upperLength - lowerLength) + 1e-3), (upperLength + lowerLength) * 0.9999)
  const direction = reach.normalize()
  const aside = pole.clone().addScaledVector(direction, -pole.dot(direction)).normalize()
  const cosine = (upperLength ** 2 + distance ** 2 - lowerLength ** 2) / (2 * upperLength * distance)
  const middle = root.clone().addScaledVector(direction, upperLength * cosine).addScaledVector(aside, upperLength * Math.sqrt(Math.max(0, 1 - cosine ** 2)))
  const end = root.clone().addScaledVector(direction, distance)
  const upper = facing(root.clone().sub(middle), front)
  const hinge = RIGHT.clone().applyQuaternion(upper)
  const down = middle.clone().sub(end)
  return { upper, lower: facing(down, hinge.cross(down)) }
}

/** The turn that points the top of a bone `up` and its front towards `front`. */
function facing(up: Vector3, front: Vector3): Quaternion {
  const y = up.clone().normalize()
  const z = front.clone().addScaledVector(y, -front.dot(y)).normalize()
  return new Quaternion().setFromRotationMatrix(new Matrix4().makeBasis(y.clone().cross(z), y, z))
}
