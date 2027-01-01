import type { WallSegments } from '../buildings/wall-segments.ts'
import type { HeightPatch } from '../ground/height-patch.ts'
import type { SurfacePlan } from '../ground/lay-surfaces.ts'
import type { FurniturePlacements } from '../streets/place-furniture.ts'
import type { ParkedPlacements } from '../parking/placed-cars.ts'
import type { TreePlacements } from '../trees/tree-placement.ts'
import type { MeshData } from '../geometry/mesh-data.ts'

export interface TileRequest {
  column: number
  row: number
  /** Side of the surface texture, in pixels. */
  surfacePixels: number
}

export interface TileParts {
  column: number
  row: number
  heights: HeightPatch
  ground: MeshData
  land: ImageBitmap
  surfaces: ImageBitmap
  surfacePlan: SurfacePlan
  buildings: MeshData
  walls: WallSegments
  bridges: MeshData
  barriers: MeshData
  shops: MeshData
  signs: ImageBitmap
  trees: TreePlacements
  furniture: FurniturePlacements
  parked: ParkedPlacements
}

export type TileReply = { parts: TileParts } | { failed: { column: number; row: number } }
