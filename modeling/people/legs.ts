import { Quaternion, Vector3 } from 'three'
import { type Bone, HIP_SIDE, LEG } from './skeleton.ts'

const DOWN = new Vector3(0, -1, 0)
const RIGHT = new Vector3(1, 0, 0)
const FORWARD = new Vector3(0, 0, 1)
const HALF = LEG / 2

export interface FootGoal {
  ankle: Vector3
  /** Radians the toes point down. */
  pitch: number
  /** The toes stay flat while the heel lifts. */
  bendsToes?: boolean
}

/** Bends each leg so that its foot reaches its goal, with the knee to the front. */
export function placeLegs(hips: Vector3, goals: [left: FootGoal, right: FootGoal]): Partial<Record<Bone, Quaternion>> {
  const turns: Partial<Record<Bone, Quaternion>> = {}
  goals.forEach(({ ankle, pitch, bendsToes }, i) => {
    const side = i === 0 ? 'L' : 'R'
    const hip = hips.clone().add(new Vector3(i === 0 ? HIP_SIDE : -HIP_SIDE, 0, 0))
    const reach = ankle.clone().sub(hip)
    const distance = Math.min(reach.length(), LEG * 0.999)
    const straight = reach.normalize()
    const pole = FORWARD.clone().addScaledVector(straight, -FORWARD.dot(straight)).normalize()
    const lift = Math.sqrt(Math.max(HALF * HALF - (distance / 2) ** 2, 0))
    const thigh = straight.clone().multiplyScalar(distance / 2).addScaledVector(pole, lift).normalize()
    const shin = straight.clone().multiplyScalar(distance / 2).addScaledVector(pole, -lift).normalize()
    turns[`THIGH_${side}`] = new Quaternion().setFromUnitVectors(DOWN, thigh)
    turns[`SHIN_${side}`] = new Quaternion().setFromUnitVectors(DOWN, shin)
    turns[`FOOT_${side}`] = new Quaternion().setFromAxisAngle(RIGHT, pitch)
    turns[`TOE_${side}`] = new Quaternion().setFromAxisAngle(RIGHT, bendsToes ? pitch * 0.25 : pitch)
  })
  return turns
}
