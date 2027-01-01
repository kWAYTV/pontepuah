import { PART, PARTS, type Points } from './body-parts.ts'

/** Three axes in a row: to the left, up and to the front. */
export type Frame = Float64Array
export type Direction = Float64Array

export function createFrame(): Frame {
  return new Float64Array(9)
}

/** Points a frame `up`, with its left as close to `left` as it can be. */
export function pointUp(out: Frame, upX: number, upY: number, upZ: number, leftX: number, leftY: number, leftZ: number): Frame {
  let length = Math.sqrt(upX * upX + upY * upY + upZ * upZ) || 1
  upX /= length
  upY /= length
  upZ /= length
  const along = leftX * upX + leftY * upY + leftZ * upZ
  leftX -= upX * along
  leftY -= upY * along
  leftZ -= upZ * along
  length = Math.sqrt(leftX * leftX + leftY * leftY + leftZ * leftZ)
  if (length < 1e-8) {
    const isSideways = Math.abs(upX) >= 0.9
    leftX = isSideways ? -upY * upX : 1 - upX * upX
    leftY = isSideways ? 1 - upY * upY : -upX * upY
    leftZ = isSideways ? -upY * upZ : -upX * upZ
    length = Math.sqrt(leftX * leftX + leftY * leftY + leftZ * leftZ)
  }
  leftX /= length
  leftY /= length
  leftZ /= length
  out[0] = leftX
  out[1] = leftY
  out[2] = leftZ
  out[3] = upX
  out[4] = upY
  out[5] = upZ
  out[6] = leftY * upZ - leftZ * upY
  out[7] = leftZ * upX - leftX * upZ
  out[8] = leftX * upY - leftY * upX
  return out
}

export function pelvisFrame(out: Frame, points: Points): Frame {
  const [left, right, spine] = [PART.HIP_L * 3, PART.HIP_R * 3, PART.SPINE * 3]
  return pointUp(
    out,
    points[spine] - (points[left] + points[right]) * 0.5,
    points[spine + 1] - (points[left + 1] + points[right + 1]) * 0.5,
    points[spine + 2] - (points[left + 2] + points[right + 2]) * 0.5,
    points[left] - points[right],
    points[left + 1] - points[right + 1],
    points[left + 2] - points[right + 2],
  )
}

export function chestFrame(out: Frame, points: Points): Frame {
  const [spine, neck, left, right] = [PART.SPINE * 3, PART.NECK * 3, PART.SHOULDER_L * 3, PART.SHOULDER_R * 3]
  return pointUp(
    out,
    points[neck] - points[spine],
    points[neck + 1] - points[spine + 1],
    points[neck + 2] - points[spine + 2],
    points[left] - points[right],
    points[left + 1] - points[right + 1],
    points[left + 2] - points[right + 2],
  )
}

/** The same frame upside down, for what grows up from it instead of hanging. */
export function turnOver(out: Frame, frame: Frame): Frame {
  out.set(frame)
  out[3] = -frame[3]
  out[4] = -frame[4]
  out[5] = -frame[5]
  return out
}

/** How far a limb that hangs from `frame` is raised to the front and to its own side, in radians. */
export function anglesOf(frame: Frame, x: number, y: number, z: number, outward: number, out: Float64Array) {
  const aside = (x * frame[0] + y * frame[1] + z * frame[2]) * outward
  const up = x * frame[3] + y * frame[4] + z * frame[5]
  const front = x * frame[6] + y * frame[7] + z * frame[8]
  out[0] = Math.atan2(front, -up)
  out[1] = Math.asin(Math.max(-1, Math.min(1, aside)))
}

export function directionAt(frame: Frame, toFront: number, toSide: number, outward: number, out: Direction) {
  const aside = Math.sin(toSide) * outward
  const up = -Math.cos(toSide) * Math.cos(toFront)
  const front = Math.cos(toSide) * Math.sin(toFront)
  for (let axis = 0; axis < 3; axis++) out[axis] = aside * frame[axis] + up * frame[3 + axis] + front * frame[6 + axis]
}

const before = new Float64Array(PARTS * 3)

/**
 * Turns a limb about its joint from one direction towards another. Limb and joint then move back together,
 * so the body as a whole keeps its momentum.
 */
export function turnLimb(points: Points, lightness: Float64Array, limb: readonly number[], joint: number, from: Direction, to: Direction, share: number) {
  let [pushX, pushY, pushZ, mass] = [0, 0, 0, 1 / lightness[joint]]
  for (const part of limb) {
    const o = part * 3
    for (let axis = 0; axis < 3; axis++) before[o + axis] = points[o + axis]
    turnPoint(points, o, joint * 3, from, to, share)
    const weight = 1 / lightness[part]
    pushX += (points[o] - before[o]) * weight
    pushY += (points[o + 1] - before[o + 1]) * weight
    pushZ += (points[o + 2] - before[o + 2]) * weight
    mass += weight
  }
  for (let k = 0; k <= limb.length; k++) {
    const o = (k < limb.length ? limb[k] : joint) * 3
    points[o] -= pushX / mass
    points[o + 1] -= pushY / mass
    points[o + 2] -= pushZ / mass
  }
}

function turnPoint(points: Points, o: number, center: number, [ax, ay, az]: Direction, to: Direction, share: number) {
  let bx = ax + (to[0] - ax) * share
  let by = ay + (to[1] - ay) * share
  let bz = az + (to[2] - az) * share
  const length = Math.sqrt(bx * bx + by * by + bz * bz)
  if (length < 1e-9) return
  bx /= length
  by /= length
  bz /= length
  let axisX = ay * bz - az * by
  let axisY = az * bx - ax * bz
  let axisZ = ax * by - ay * bx
  const sine = Math.sqrt(axisX * axisX + axisY * axisY + axisZ * axisZ)
  if (sine < 1e-7) return
  axisX /= sine
  axisY /= sine
  axisZ /= sine
  const cosine = ax * bx + ay * by + az * bz
  const x = points[o] - points[center]
  const y = points[o + 1] - points[center + 1]
  const z = points[o + 2] - points[center + 2]
  const along = (axisX * x + axisY * y + axisZ * z) * (1 - cosine)
  points[o] = points[center] + x * cosine + (axisY * z - axisZ * y) * sine + axisX * along
  points[o + 1] = points[center + 1] + y * cosine + (axisZ * x - axisX * z) * sine + axisY * along
  points[o + 2] = points[center + 2] + z * cosine + (axisX * y - axisY * x) * sine + axisZ * along
}
