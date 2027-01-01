import type { MeshData } from '../geometry/mesh-data.ts'

export interface Foot {
  x: number
  y: number
  z: number
}

interface Block {
  thickness: number
  top: number
  /** How far it goes into the ground. */
  foot: number
}

const SOLID = [0, -1]

/** Walls, hedges and railings of a tile in one mesh. `bars` holds metres along and share of the height. */
export class BarrierMesh {
  private readonly positions: number[] = []
  private readonly normals: number[] = []
  private readonly colors: number[] = []
  private readonly barPositions: number[] = []
  private readonly triangles: number[] = []

  block(a: Foot, b: Foot, { thickness, top, foot }: Block, color: readonly number[]) {
    const length = Math.hypot(b.x - a.x, b.z - a.z) || 1
    const side = { x: (-(b.z - a.z) / length) * (thickness / 2), z: ((b.x - a.x) / length) * (thickness / 2) }
    const corner = (end: Foot, sign: number, up: number) => [end.x + side.x * sign, end.y + up, end.z + side.z * sign]
    const outward = [(side.x * 2) / thickness, 0, (side.z * 2) / thickness]
    const along = [(b.x - a.x) / length, 0, (b.z - a.z) / length]
    this.face([corner(b, 1, -foot), corner(a, 1, -foot), corner(a, 1, top), corner(b, 1, top)], outward, color)
    this.face([corner(a, -1, -foot), corner(b, -1, -foot), corner(b, -1, top), corner(a, -1, top)], negative(outward), color)
    this.face([corner(b, 1, top), corner(a, 1, top), corner(a, -1, top), corner(b, -1, top)], [0, 1, 0], color)
    this.face([corner(b, -1, -foot), corner(b, 1, -foot), corner(b, 1, top), corner(b, -1, top)], along, color)
    this.face([corner(a, 1, -foot), corner(a, -1, -foot), corner(a, -1, top), corner(a, 1, top)], negative(along), color)
  }

  /** A flat strip whose gaps are cut out by the material. */
  bars(a: Foot, b: Foot, top: number, color: readonly number[]) {
    const length = Math.hypot(b.x - a.x, b.z - a.z)
    const strip = [[a.x, a.y, a.z], [b.x, b.y, b.z], [b.x, b.y + top, b.z], [a.x, a.y + top, a.z]]
    this.face(strip, [0, 1, 0], color, [[0, 0], [length, 0], [length, 1], [0, 1]])
  }

  toMeshData(): MeshData {
    return {
      vertices: {
        position: { array: Float32Array.from(this.positions), size: 3 },
        normal: { array: Int8Array.from(this.normals), size: 4, normalized: true },
        color: { array: Uint8Array.from(this.colors), size: 4, normalized: true },
        bars: { array: Float32Array.from(this.barPositions), size: 2 },
      },
      index: Uint32Array.from(this.triangles),
    }
  }

  private face(corners: number[][], normal: number[], color: readonly number[], bars?: number[][]) {
    const first = this.positions.length / 3
    corners.forEach((corner, i) => {
      this.positions.push(...corner)
      this.normals.push(normal[0] * 127, normal[1] * 127, normal[2] * 127, 0)
      this.colors.push(...color, 255)
      this.barPositions.push(...(bars?.[i] ?? SOLID))
    })
    this.triangles.push(first, first + 1, first + 2, first, first + 2, first + 3)
  }
}

function negative(vector: number[]): number[] {
  return vector.map((value) => -value)
}
