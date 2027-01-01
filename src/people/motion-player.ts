import type { MotionName, MotionRecord } from './people-file.ts'

export const NUMBERS_PER_BONE = 8
export const NUMBERS_PER_POSE = 17 * NUMBERS_PER_BONE
const FADE_SECONDS = 0.25

/** Writes the pose of a motion that happens once, `at` from 0 to 1 of the way. */
export function writeMoment(motion: MotionRecord, at: number, target: Float32Array) {
  mix(motion, (Math.min(at, 0.9999) * (motion.frames - 1)) / motion.frames, 1, target, 0)
}

/** Moves one body, easing from each motion into the next. */
export class MotionPlayer {
  private readonly motions: Record<MotionName, MotionRecord>
  private motion: MotionName
  private at = 0
  private previous: { motion: MotionName; at: number } | undefined
  private fade = 1

  constructor(motions: Record<MotionName, MotionRecord>, motion: MotionName, at: number) {
    this.motions = motions
    this.motion = motion
    this.at = at
  }

  /** `travelled` is the ground covered since the last time, in metres. */
  advance(motion: MotionName, seconds: number, travelled: number) {
    if (motion !== this.motion) {
      this.previous = { motion: this.motion, at: this.at }
      const keepsStep = this.motions[motion].travel > 0 && this.motions[this.motion].travel > 0
      if (!keepsStep) this.at = 0
      this.motion = motion
      this.fade = 0
    }
    this.fade = Math.min(this.fade + seconds / FADE_SECONDS, 1)
    const { travel, length } = this.motions[motion]
    this.at = (this.at + (travel > 0 ? travelled / travel : seconds / length)) % 1
  }

  /** Writes the pose at `start`. */
  write(target: Float32Array, start: number) {
    mix(this.motions[this.motion], this.at, 1, target, start)
    if (this.fade < 1 && this.previous) mix(this.motions[this.previous.motion], this.previous.at, 1 - this.fade, target, start)
  }
}

function mix({ frames, poses }: MotionRecord, at: number, share: number, target: Float32Array, start: number) {
  const frame = at * frames
  const first = Math.floor(frame) % frames
  const next = (first + 1) % frames
  const t = frame - Math.floor(frame)
  const [a, b] = [first * NUMBERS_PER_POSE, next * NUMBERS_PER_POSE]
  for (let bone = 0; bone < NUMBERS_PER_POSE; bone += NUMBERS_PER_BONE) {
    // Opposite numbers are the same turn, so both have to be on the same side before mixing them.
    const flip = sign(poses, a + bone, poses, b + bone)
    const flipTarget = share < 1 ? sign(target, start + bone, poses, a + bone) : 1
    for (let i = 0; i < NUMBERS_PER_BONE; i++) {
      const isTurn = i < 4
      const from = poses[a + bone + i]
      const to = poses[b + bone + i] * (isTurn ? flip : 1)
      const value = (from + (to - from) * t) * (isTurn ? flipTarget : 1)
      const known = share < 1 ? target[start + bone + i] : 0
      target[start + bone + i] = known + (value - known) * share
    }
  }
}

function sign(a: Float32Array, i: number, b: Float32Array, k: number): number {
  return a[i] * b[k] + a[i + 1] * b[k + 1] + a[i + 2] * b[k + 2] + a[i + 3] * b[k + 3] < 0 ? -1 : 1
}
