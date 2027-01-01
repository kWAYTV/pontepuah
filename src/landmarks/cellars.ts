import { Vector3 } from 'three'
import type { LandmarkRecord } from '../../city-format/city.ts'

type Ring = NonNullable<LandmarkRecord['cellar']>

/** The rooms below the street. There is no ground over them, so that people can go down. */
export class Cellars {
  /** The sides of each cellar as lines: a point is inside where x * X + z * Y + Z is positive for all of them. */
  readonly sides: Vector3[][]

  constructor(landmarks: LandmarkRecord[]) {
    this.sides = landmarks.flatMap(({ cellar }) => (cellar ? [sidesOf(cellar)] : []))
  }

  has(x: number, z: number): boolean {
    return this.sides.some((sides) => sides.every((side) => x * side.x + z * side.y + side.z > 0))
  }
}

function sidesOf(ring: Ring): Vector3[] {
  const [middleX, middleZ] = [0, 1].map((axis) => ring.reduce((sum, corner) => sum + corner[axis], 0) / ring.length)
  return ring.map(([ax, az], i) => {
    const [bx, bz] = ring[(i + 1) % ring.length]
    const side = new Vector3(az - bz, bx - ax, ax * bz - bx * az)
    return middleX * side.x + middleZ * side.y + side.z > 0 ? side : side.negate()
  })
}
