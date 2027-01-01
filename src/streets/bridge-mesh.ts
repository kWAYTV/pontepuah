import type { MeshData } from '../geometry/mesh-data.ts'
import type { Street } from './street.ts'

/** Points of a cross-section: metres to the right of the centre line, and above the deck. */
export type Profile = [right: number, up: number][]

interface Column {
  x: number
  z: number
  /** The way the bridge goes, in radians. */
  heading: number
  /** Metres along the bridge and across it. */
  depth: number
  width: number
  bottom: number
  top: number
}

/** Positions are from the tile's corner. */
export class BridgeMesh {
  private readonly positions: number[] = []
  private readonly normals: number[] = []
  private readonly colors: number[] = []
  private readonly triangles: number[] = []
  private readonly left: number
  private readonly top: number

  constructor(left: number, top: number) {
    this.left = left
    this.top = top
  }

  /** Sweeps each side of the profile along the bridge. */
  ribbon({ path, deck }: Pick<Street, 'path' | 'deck'>, profile: Profile, color: number[]) {
    const directions = directionsOf(path)
    for (let side = 1; side < profile.length; side++) {
      const [a, b] = [profile[side - 1], profile[side]]
      const length = Math.hypot(b[0] - a[0], b[1] - a[1])
      const normal = [-(b[1] - a[1]) / length, (b[0] - a[0]) / length]
      const first = this.positions.length / 3
      directions.forEach(([dx, dz], i) => {
        for (const [right, up] of [a, b]) {
          this.vertex(
            [path[i * 2] - dz * right, deck![i] + up, path[i * 2 + 1] + dx * right],
            [-dz * normal[0], normal[1], dx * normal[0]],
            color,
          )
        }
        if (i > 0) {
          const v = first + i * 2
          this.triangles.push(v - 2, v - 1, v, v - 1, v + 1, v)
        }
      })
    }
  }

  column({ x, z, heading, depth, width, bottom, top }: Column, color: number[]) {
    const [dx, dz] = [Math.cos(heading), Math.sin(heading)]
    const corner = (along: number, across: number, y: number) => [x + dx * along - dz * across, y, z + dz * along + dx * across]
    const outline = [[1, 1], [-1, 1], [-1, -1], [1, -1]].map(([a, b]) => [(a * depth) / 2, (b * width) / 2])
    outline.forEach(([along, across], i) => {
      const [nextAlong, nextAcross] = outline[(i + 1) % 4]
      const [outAlong, outAcross] = [Math.sign(along + nextAlong), Math.sign(across + nextAcross)]
      const normal = [dx * outAlong - dz * outAcross, 0, dz * outAlong + dx * outAcross]
      const first = this.positions.length / 3
      this.vertex(corner(along, across, bottom), normal, color)
      this.vertex(corner(along, across, top), normal, color)
      this.vertex(corner(nextAlong, nextAcross, bottom), normal, color)
      this.vertex(corner(nextAlong, nextAcross, top), normal, color)
      this.triangles.push(first, first + 1, first + 2, first + 1, first + 3, first + 2)
    })
  }

  toMeshData(): MeshData {
    return {
      vertices: {
        position: { array: Float32Array.from(this.positions), size: 3 },
        normal: { array: Int8Array.from(this.normals), size: 4, normalized: true },
        color: { array: Uint8Array.from(this.colors), size: 4, normalized: true },
      },
      index: Uint32Array.from(this.triangles),
    }
  }

  private vertex([x, y, z]: number[], normal: number[], color: number[]) {
    this.positions.push(x - this.left, y, z - this.top)
    this.normals.push(normal[0] * 127, normal[1] * 127, normal[2] * 127, 0)
    this.colors.push(...color, 255)
  }
}

function directionsOf(path: Float32Array): [number, number][] {
  const last = path.length / 2 - 1
  return Array.from({ length: last + 1 }, (_, i) => {
    const before = Math.max(i - 1, 0) * 2
    const after = Math.min(i + 1, last) * 2
    const dx = path[after] - path[before]
    const dz = path[after + 1] - path[before + 1]
    const length = Math.hypot(dx, dz) || 1
    return [dx / length, dz / length]
  })
}
