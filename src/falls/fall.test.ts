import { readFileSync } from 'node:fs'
import { BoxGeometry } from 'three'
import { beforeEach, expect, test, vi } from 'vitest'
import type { Pose } from '../people/figures.ts'
import { NUMBERS_PER_POSE, writeMoment } from '../people/motion-player.ts'
import type { MotionName, MotionRecord } from '../people/people-file.ts'
import { BodyPose } from './body-pose.ts'
import { PART, type Points } from './body-parts.ts'
import type { Ground } from './contacts.ts'
import { Fall } from './fall.ts'
import { StrikingVehicle } from './striking-vehicle.ts'
import { VehicleShape } from './vehicle-shape.ts'

const FRAME = 1 / 60
const { joints, motions } = readMen()
const bones = new BodyPose(joints)
const ground = { footing: { heightAt: () => 0 }, walls: { pushOut: () => undefined } } as unknown as Ground
const shape = new VehicleShape([new BoxGeometry(2.4, 0.6, 1.8).translate(-0.3, 1.1, 0), new BoxGeometry(4.4, 0.6, 1.8).translate(0, 0.55, 0)], [[1.4, 0.3, 0.8], [-1.4, 0.3, 0.8]], 0.32)
let pose: Pose
let limbs: Float32Array

beforeEach(() => {
  pose = standing()
  limbs = new Float32Array(NUMBERS_PER_POSE)
  writeMoment(motions.idle, 0, limbs)
})

test('the parts of a body give back the same pose', () => {
  const parts = bones.partsOf(limbs, pose, pose.heading)
  const written = new Float32Array(NUMBERS_PER_POSE)
  bones.write(parts, pose, written)
  const again = bones.partsOf(written, pose, Math.PI / 2)
  parts.forEach((value, i) => expect(again[i]).toBeCloseTo(value, 1))
  expect(parts[PART.HEAD * 3 + 1]).toBeGreaterThan(1.5)
})

const FALLS = 20

test.each([2.8, 10, 22])('everyone hit at %d m/s is thrown over, lies down and gets up again', (speed) => {
  for (let seed = 1; seed <= FALLS; seed++) {
    vi.spyOn(Math, 'random').mockImplementation(randomFrom(seed))
    pose = standing()
    const { isOver, lay, lowest, highest } = hit(speed)
    expect({ seed, isOver, lay }).toEqual({ seed, isOver: true, lay: true })
    expect(lowest).toBeGreaterThan(-0.06)
    expect(highest).toBeLessThan(6)
    if (speed >= 10) expect(pose.x).toBeGreaterThan(3)
  }
  vi.restoreAllMocks()
})

/** Drives a braking car into the person. */
function hit(speed: number) {
  const fall = new Fall(pose, limbs, bones, motions, ground)
  const car = { x: 0, y: 0, z: 0, heading: 0, pitch: 0, roll: 0, steering: 0, wheelTurn: 0, color: 0, kind: 'car' as const }
  const vehicle = new StrikingVehicle(shape, car)
  fall.flail(speed, 0)
  const bone = lengthOf(bones.partsOf(pose.limbs!, pose, Math.PI / 2), PART.HIP_L, PART.KNEE_L)
  let [seconds, lowest, highest, lay] = [0, Infinity, -Infinity, false]
  for (let moving = speed; !fall.isOver && seconds < 25; seconds += FRAME) {
    moving = Math.max(moving - 9 * FRAME, 0)
    car.x += moving * FRAME
    vehicle.follow(car, FRAME)
    fall.update(FRAME, [vehicle])
    if (!pose.limbs) break
    const parts = bones.partsOf(pose.limbs, pose, Math.PI / 2)
    const heights = parts.filter((_, i) => i % 3 === 1)
    lowest = Math.min(lowest, ...heights)
    highest = Math.max(highest, ...heights)
    lay ||= Math.max(...heights) < 0.6
    expect(lengthOf(parts, PART.HIP_L, PART.KNEE_L)).toBeCloseTo(bone, 0.5)
    expect(parts.every(Number.isFinite)).toBe(true)
  }
  return { isOver: fall.isOver, lay, lowest, highest }
}

function standing(): Pose {
  return { x: 3, y: 0, z: 0.3, heading: 1.2, motion: 'idle', travelled: 0, size: 1 }
}

/** The same numbers every time for the same seed. */
function randomFrom(seed: number): () => number {
  let state = seed * 7919
  return () => (state = (state * 1664525 + 1013904223) % 2 ** 32) / 2 ** 32
}

function lengthOf(parts: Points, a: number, b: number): number {
  return Math.hypot(...[0, 1, 2].map((axis) => parts[a * 3 + axis] - parts[b * 3 + axis]))
}

/** The people file, without its picture. */
function readMen(): { joints: number[]; motions: Record<MotionName, MotionRecord> } {
  const file = readFileSync('public/people/people.bin')
  const length = file.readUInt32LE(0)
  const header = JSON.parse(file.toString('utf8', 4, 4 + length))
  const bytes = new Uint8Array(file).buffer
  const read = ([start, size]: [number, number]) => new Float32Array(bytes.slice(4 + length + start, 4 + length + start + size))
  const motions = Object.entries(header.motions[0] as Record<MotionName, MotionRecord & { poses: [number, number] }>)
  return { joints: header.joints[0], motions: Object.fromEntries(motions.map(([name, motion]) => [name, { ...motion, poses: read(motion.poses) }])) as Record<MotionName, MotionRecord> }
}
