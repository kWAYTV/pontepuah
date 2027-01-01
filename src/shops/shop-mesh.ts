import type { MeshData } from '../geometry/mesh-data.ts'
import type { SignArea } from './paint-signs.ts'
import type { Shop } from './shop.ts'

interface WindowShape {
  width: number
  foot: number
  top: number
  shop: Shop
}

/** The parts the shop shader knows. */
const [WINDOW, SIGN, SOLID] = [0, 1, 2]

export class ShopMesh {
  private readonly positions: number[] = []
  private readonly normals: number[] = []
  private readonly tints: number[] = []
  private readonly parts: number[] = []
  private readonly places: number[] = []
  private readonly triangles: number[] = []

  /** A point of a shopfront: metres to its right as seen from the street, up, and out of the wall. */
  pointOf({ x, y, z, normal: [nx, nz] }: Shop, across: number, up: number, out: number): number[] {
    return [x + nz * across + nx * out, y + up, z - nx * across + nz * out]
  }

  window(corners: number[][], normal: number[], { width, foot, top, shop }: WindowShape) {
    const places = [[0, foot], [width, foot], [width, top], [0, top]]
    this.quad(corners, normal, shop.background, [WINDOW, shop.interior, shop.seed, shop.isClub ? 1 : 0], places, [width, top])
  }

  sign(corners: number[][], normal: number[], { left, top, right, bottom }: SignArea) {
    this.quad(corners, normal, '#ffffff', [SIGN, 0, 0, 0], [[left, bottom], [right, bottom], [right, top], [left, top]])
  }

  solid(corners: number[][], normal: number[], color: string) {
    this.quad(corners, normal, color, [SOLID, 0, 0, 0], [[0, 0], [0, 0], [0, 0], [0, 0]])
  }

  toMeshData(): MeshData {
    return {
      vertices: {
        position: { array: Float32Array.from(this.positions), size: 3 },
        normal: { array: Int8Array.from(this.normals), size: 4, normalized: true },
        tint: { array: Uint8Array.from(this.tints), size: 4, normalized: true },
        part: { array: Uint8Array.from(this.parts), size: 4 },
        place: { array: Float32Array.from(this.places), size: 4 },
      },
      index: Uint32Array.from(this.triangles),
    }
  }

  private quad(corners: number[][], normal: number[], color: string, part: number[], places: number[][], size = [1, 1]) {
    const first = this.positions.length / 3
    const tint = [1, 3, 5].map((start) => Number.parseInt(color.slice(start, start + 2), 16))
    corners.forEach((corner, i) => {
      this.positions.push(...corner)
      this.normals.push(normal[0] * 127, normal[1] * 127, normal[2] * 127, 0)
      this.tints.push(...tint, 255)
      this.parts.push(...part)
      this.places.push(...places[i], ...size)
    })
    this.triangles.push(first, first + 1, first + 2, first, first + 2, first + 3)
  }
}
