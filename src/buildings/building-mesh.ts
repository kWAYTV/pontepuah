import type { FloorKind } from '../../city-format/city.ts'
import type { MeshData } from '../geometry/mesh-data.ts'
import type { Color } from './building-looks.ts'
import type { FacadePlan } from './facade-plan.ts'

export type SurfaceMaterial = FacadePlan['material'] | 'roof-tiles' | 'flat-roof'

/** The numbers the facade shader knows materials and floors by. */
export const MATERIALS: SurfaceMaterial[] = ['plaster', 'roof-tiles', 'flat-roof', 'granite', 'brick', 'tile', 'panels', 'glass', 'metal']
export const FLOORS: FloorKind[] = [
  'blank', 'windows', 'tall-windows', 'balconies', 'long-balcony', 'terrace', 'gallery', 'bay-gallery', 'ribbon', 'glass',
  'doors', 'garage', 'shop', 'arches', 'columns',
]

export interface Surface {
  material: SurfaceMaterial
  color: Color
  frame: Color
  /** 0 to 255, varies windows. */
  seed: number
}

export interface SurfacePoint {
  position: number[]
  /** Bays across and share of the floor up, or metres on roofs. */
  bay: [across: number, up: number]
}

export interface FloorShape {
  kind: FloorKind
  number: number
  /** Metres. */
  bayWidth: number
  height: number
}

const ROOF: FloorShape = { kind: 'blank', number: 0, bayWidth: 1, height: 1 }

/** Collects every building of a tile in one mesh, so the whole tile is one draw. */
export class BuildingMesh {
  private readonly positions: number[] = []
  private readonly normals: number[] = []
  private readonly tints: number[] = []
  private readonly frames: number[] = []
  private readonly facades: number[] = []
  private readonly bays: number[] = []
  private readonly triangles: number[] = []

  vertex({ position, bay }: SurfacePoint, normal: number[], surface: Surface, floor = ROOF): number {
    this.positions.push(position[0], position[1], position[2])
    this.normals.push(normal[0] * 127, normal[1] * 127, normal[2] * 127, 0)
    this.tints.push(...surface.color, 255)
    this.frames.push(...surface.frame, floor.number)
    this.facades.push(MATERIALS.indexOf(surface.material), surface.seed, FLOORS.indexOf(floor.kind), 0)
    this.bays.push(bay[0], bay[1], floor.bayWidth, floor.height)
    return this.positions.length / 3 - 1
  }

  triangle(a: number, b: number, c: number) {
    this.triangles.push(a, b, c)
  }

  /** Corners run anticlockwise as seen from outside. */
  quad(points: SurfacePoint[], normal: number[], surface: Surface, floor?: FloorShape) {
    const [a, b, c, d] = points.map((point) => this.vertex(point, normal, surface, floor))
    this.triangle(a, b, c)
    this.triangle(a, c, d)
  }

  toMeshData(): MeshData {
    return {
      vertices: {
        position: { array: Float32Array.from(this.positions), size: 3 },
        normal: { array: Int8Array.from(this.normals), size: 4, normalized: true },
        tint: { array: Uint8Array.from(this.tints), size: 4, normalized: true },
        frame: { array: Uint8Array.from(this.frames), size: 4 },
        facade: { array: Uint8Array.from(this.facades), size: 4 },
        bay: { array: Float32Array.from(this.bays), size: 4 },
      },
      index: Uint32Array.from(this.triangles),
    }
  }
}
