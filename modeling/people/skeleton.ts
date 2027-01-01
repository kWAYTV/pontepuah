import { Quaternion, Vector3 } from 'three'

/** The 17 bones of every person, in the order of the source file. They stand at the origin and face +z. */
export const BONES = [
  'PELVIS', 'CHEST', 'HEAD', 'UPPER_ARM_L', 'FOREARM_L', 'UPPER_ARM_R', 'FOREARM_R', 'THIGH_L', 'SHIN_L', 'FOOT_L', 'TOE_L',
  'THIGH_R', 'SHIN_R', 'FOOT_R', 'TOE_R', 'HAND_L', 'HAND_R',
] as const
export type Bone = (typeof BONES)[number]
export type Turns = Partial<Record<Bone, Quaternion>>

export const ANKLE = 0.08
export const LEG = 0.84
export const HIP = 0.92
export const HIP_SIDE = 0.09
const PELVIS = 0.96
export const ARM_ANGLE = 0.14
export const UPPER_ARM = 0.3
export const FOREARM = 0.255
const SIDES = [['L', 1], ['R', -1]] as const

/** Where each joint is before the body moves. */
export function bindJoints(female: boolean): Record<Bone, Vector3> {
  const [shoulderSide, shoulderHeight] = female ? [0.18, 1.415] : [0.2, 1.43]
  const joints = {
    PELVIS: new Vector3(0, PELVIS, 0),
    CHEST: new Vector3(0, 1.12, -0.01),
    HEAD: new Vector3(0, 1.52, -0.012),
  } as Record<Bone, Vector3>
  for (const [name, side] of SIDES) {
    const arm = (length: number) =>
      new Vector3(side * (shoulderSide + Math.sin(ARM_ANGLE) * length), shoulderHeight - Math.cos(ARM_ANGLE) * length, -0.015)
    joints[`UPPER_ARM_${name}`] = arm(0)
    joints[`FOREARM_${name}`] = arm(UPPER_ARM)
    joints[`HAND_${name}`] = arm(UPPER_ARM + FOREARM)
    joints[`THIGH_${name}`] = new Vector3(side * HIP_SIDE, HIP, 0)
    joints[`SHIN_${name}`] = new Vector3(side * HIP_SIDE, ANKLE + LEG / 2, 0)
    joints[`FOOT_${name}`] = new Vector3(side * HIP_SIDE, ANKLE, 0)
    joints[`TOE_${name}`] = new Vector3(side * HIP_SIDE, 0.02, 0.135)
  }
  return joints
}

const PARENTS: Partial<Record<Bone, Bone>> = {
  CHEST: 'PELVIS', HEAD: 'CHEST',
  UPPER_ARM_L: 'CHEST', FOREARM_L: 'UPPER_ARM_L', HAND_L: 'FOREARM_L',
  UPPER_ARM_R: 'CHEST', FOREARM_R: 'UPPER_ARM_R', HAND_R: 'FOREARM_R',
  THIGH_L: 'PELVIS', SHIN_L: 'THIGH_L', FOOT_L: 'SHIN_L', TOE_L: 'FOOT_L',
  THIGH_R: 'PELVIS', SHIN_R: 'THIGH_R', FOOT_R: 'SHIN_R', TOE_R: 'FOOT_R',
}
const ORDER: Bone[] = [
  'PELVIS', 'CHEST', 'HEAD', 'UPPER_ARM_L', 'FOREARM_L', 'HAND_L', 'UPPER_ARM_R', 'FOREARM_R', 'HAND_R',
  'THIGH_L', 'SHIN_L', 'FOOT_L', 'TOE_L', 'THIGH_R', 'SHIN_R', 'FOOT_R', 'TOE_R',
]

export type Joints = Record<Bone, Vector3>

/** Moves every joint. `turns` are from the bind pose, in the person's space. */
export function moveJoints(bind: Joints, turns: Record<Bone, Quaternion>, pelvis: Vector3): Joints {
  const joints = { PELVIS: pelvis.clone() } as Joints
  for (const bone of ORDER.slice(1)) {
    const parent = PARENTS[bone]!
    joints[bone] = bind[bone].clone().sub(bind[parent]).applyQuaternion(turns[parent]).add(joints[parent])
  }
  return joints
}

/** Eight numbers per bone: the turn, then what to add to a turned point of the bind pose, and a spare. */
export function encodePose(bind: Joints, turns: Record<Bone, Quaternion>, pelvis: Vector3): number[] {
  const joints = moveJoints(bind, turns, pelvis)
  return BONES.flatMap((bone) => {
    const turn = turns[bone]
    const shift = joints[bone].clone().sub(bind[bone].clone().applyQuaternion(turn))
    return [turn.x, turn.y, turn.z, turn.w, shift.x, shift.y, shift.z, 0]
  })
}
