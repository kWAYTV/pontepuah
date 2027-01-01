import type { BufferGeometry } from 'three'

const CELL = 0.08
const WHEEL_WIDTH = 0.14

/**
 * The body of a vehicle as people fall on it: how high it is at each spot, and where it ends.
 * Measured from its model, which faces +x and has its right side at +z.
 */
export class VehicleShape {
  readonly front: number
  readonly back: number
  readonly halfWidth: number
  /** From its middle to its farthest corner. */
  readonly reach: number
  private readonly lengthCells: number
  private readonly widthCells: number
  private readonly tops: Float32Array
  private readonly bottoms: Float32Array
  private readonly halfWidths: Float32Array
  private readonly wheels: number[][]
  private readonly wheelRadius: number

  constructor(bodies: BufferGeometry[], wheels: number[][], wheelRadius: number) {
    for (const body of bodies) body.computeBoundingBox()
    const boxes = bodies.map(({ boundingBox }) => boundingBox!)
    this.front = Math.max(...boxes.map(({ max }) => max.x))
    this.back = Math.min(...boxes.map(({ min }) => min.x))
    this.halfWidth = Math.max(...boxes.flatMap(({ min, max }) => [max.z, -min.z]))
    this.reach = Math.hypot(Math.max(this.front, -this.back), this.halfWidth)
    this.wheels = wheels
    this.wheelRadius = wheelRadius
    this.lengthCells = Math.ceil((this.front - this.back) / CELL) + 1
    this.widthCells = Math.ceil((this.halfWidth * 2) / CELL) + 1
    this.tops = new Float32Array(this.lengthCells * this.widthCells).fill(-Infinity)
    this.bottoms = new Float32Array(this.lengthCells).fill(Infinity)
    this.halfWidths = new Float32Array(this.lengthCells)
    for (const body of bodies) this.measure(body)
    this.fillGaps()
  }

  halfWidthAt(along: number): number {
    return this.halfWidths[this.slice(along)]
  }

  topAt(along: number, aside: number): number {
    const slice = this.slice(along)
    const column = this.column(Math.min(Math.abs(aside), this.halfWidths[slice]))
    return this.tops[slice * this.widthCells + column]
  }

  /** Whether a ball touches the body. */
  touches(along: number, up: number, aside: number, radius: number): boolean {
    if (along > this.front + radius || along < this.back - radius) return false
    const slice = this.slice(along)
    if (Math.abs(aside) > this.halfWidths[slice] + radius || up + radius < this.bottoms[slice]) return false
    return up - radius < this.topAt(along, aside)
  }

  isUnderWheel(along: number, aside: number, radius: number): boolean {
    return this.wheels.some(([x, , z]) => Math.abs(aside - z) < WHEEL_WIDTH + radius && Math.abs(along - x) < this.wheelRadius * 0.6 + radius)
  }

  private measure({ attributes: { position }, index }: BufferGeometry) {
    const count = index?.count ?? position.count
    const at = (i: number) => index?.getX(i) ?? i
    for (let i = 0; i < count; i += 3) {
      const [a, b, c] = [at(i), at(i + 1), at(i + 2)]
      const [ax, ay, az] = [position.getX(a), position.getY(a), position.getZ(a)]
      const [bx, by, bz] = [position.getX(b), position.getY(b), position.getZ(b)]
      const [cx, cy, cz] = [position.getX(c), position.getY(c), position.getZ(c)]
      this.mark(this.slice(ax), this.column(az), ay)
      this.mark(this.slice(bx), this.column(bz), by)
      this.mark(this.slice(cx), this.column(cz), cy)
      const area = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz)
      if (Math.abs(area) < 1e-10) continue
      for (let slice = this.slice(Math.min(ax, bx, cx)); slice <= this.slice(Math.max(ax, bx, cx)); slice++) {
        const x = this.back + slice * CELL
        for (let column = this.column(Math.min(az, bz, cz)); column <= this.column(Math.max(az, bz, cz)); column++) {
          const z = column * CELL - this.halfWidth
          const u = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / area
          const v = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / area
          if (u >= 0 && v >= 0 && u + v <= 1) this.mark(slice, column, u * ay + v * by + (1 - u - v) * cy)
        }
      }
    }
  }

  private mark(slice: number, column: number, height: number) {
    const cell = slice * this.widthCells + column
    if (height > this.tops[cell]) this.tops[cell] = height
    if (height < this.bottoms[slice]) this.bottoms[slice] = height
    const halfWidth = Math.abs(column * CELL - this.halfWidth)
    if (halfWidth > this.halfWidths[slice]) this.halfWidths[slice] = Math.min(halfWidth, this.halfWidth)
  }

  /** Spots the model leaves open are as high as the ones beside them. */
  private fillGaps() {
    for (let slice = 0; slice < this.lengthCells; slice++) {
      const row = this.tops.subarray(slice * this.widthCells, (slice + 1) * this.widthCells)
      const lowest = this.bottoms[slice] === Infinity ? 0 : this.bottoms[slice]
      let last = lowest
      for (let column = 0; column < row.length; column++) {
        if (row[column] === -Infinity) row[column] = last
        else last = row[column]
      }
    }
  }

  private slice(along: number): number {
    return Math.max(0, Math.min(this.lengthCells - 1, Math.round((along - this.back) / CELL)))
  }

  private column(aside: number): number {
    return Math.max(0, Math.min(this.widthCells - 1, Math.round((aside + this.halfWidth) / CELL)))
  }
}
