import { Group, type Material, Mesh, type MeshLambertMaterial } from 'three'
import { TILE_SIZE, tileOrigin } from '../../city-format/area.ts'
import type { Cellars } from '../landmarks/cellars.ts'
import { GroundMaterial } from '../ground/ground-material.ts'
import { ShopMaterial } from '../shops/shop-material.ts'
import type { Daylight } from '../sky/daylight.ts'
import type { Forest, Grove } from '../trees/forest.ts'
import { type MeshData, toGeometry } from '../geometry/mesh-data.ts'
import type { TileParts } from './tile-message.ts'

export interface TileMaterials {
  facade: MeshLambertMaterial
  bridge: MeshLambertMaterial
  barrier: MeshLambertMaterial
  forest: Forest
  daylight: Daylight
  cellars: Cellars
  anisotropy: number
}

/** Shadows are only drawn around the player, and long ones come from a little farther. */
const SHADOW_DISTANCE = 120

/** One loaded tile: everything in it that never moves. */
export class TileView extends Group {
  readonly column: number
  readonly row: number
  private readonly trim: Mesh | undefined
  private readonly grove: Grove
  private readonly shadowCasters: Mesh[] = []
  private readonly groundMaterial: GroundMaterial
  private readonly shopMaterial: ShopMaterial

  constructor(parts: TileParts, { facade, bridge, barrier, forest, daylight, cellars, anisotropy }: TileMaterials) {
    super()
    this.column = parts.column
    this.row = parts.row
    this.position.set(tileOrigin(parts.column), 0, tileOrigin(parts.row))
    this.groundMaterial = new GroundMaterial(parts.land, parts.surfaces, parts.surfacePlan, daylight, cellars, anisotropy)
    this.shopMaterial = new ShopMaterial(parts.signs, daylight, anisotropy)
    this.addMesh(parts.ground, this.groundMaterial, false)
    this.addMesh(parts.buildings, facade, true)
    this.addMesh(parts.bridges, bridge, true)
    this.trim = this.addMesh(parts.barriers, barrier, true)
    this.addMesh(parts.shops, this.shopMaterial, false)
    this.grove = forest.plant(parts.trees)
    this.add(this.grove)
    this.traverse((object) => {
      if (object instanceof Mesh && object.castShadow) this.shadowCasters.push(object)
    })
    this.updateMatrixWorld(true)
    this.traverse((object) => {
      object.matrixAutoUpdate = false
    })
  }

  showDetailsNear(x: number, z: number, detailDistance: number) {
    const dx = Math.max(Math.abs(x - this.position.x - TILE_SIZE / 2) - TILE_SIZE / 2, 0)
    const dz = Math.max(Math.abs(z - this.position.z - TILE_SIZE / 2) - TILE_SIZE / 2, 0)
    const distance = Math.hypot(dx, dz)
    if (this.trim) this.trim.visible = distance < detailDistance
    this.grove.showDetails(distance < detailDistance)
    for (const mesh of this.shadowCasters) mesh.castShadow = distance < SHADOW_DISTANCE
  }

  dispose() {
    this.groundMaterial.dispose()
    this.shopMaterial.dispose()
    this.traverse((object) => {
      if ('isInstancedMesh' in object) (object as unknown as { dispose(): void }).dispose()
      else if (object instanceof Mesh) object.geometry.dispose()
    })
  }

  private addMesh(data: MeshData, material: Material, castShadow: boolean): Mesh | undefined {
    if (data.index.length === 0) return undefined
    const mesh = new Mesh(toGeometry(data), material)
    mesh.castShadow = castShadow
    mesh.receiveShadow = true
    this.add(mesh)
    return mesh
  }
}
