import { type BufferGeometry, Group, InstancedMesh, type Material, Mesh, MeshBasicMaterial, MeshLambertMaterial } from 'three'
import { FURNITURE_KINDS } from '../../city-format/city.ts'
import { placeInstance } from '../geometry/instances.ts'
import type { ModelLibrary } from '../models/model-library.ts'
import type { Daylight } from '../sky/daylight.ts'
import { createLampGlowMaterial, lampGlowGeometry } from './lamp-glow.ts'
import type { FurniturePlacements } from './place-furniture.ts'

interface Piece {
  geometry: BufferGeometry
  material: Material
}

/** How far the player goes before the pieces to draw are chosen again. */
const REFRESH_DISTANCE = 8
const ROOM_TO_GROW = 64

interface Placed {
  x: number
  y: number
  z: number
  heading: number
}

/** Everything small that stands in the streets. Only what is close to the player is drawn. */
export class StreetFurniture extends Group {
  private readonly pieces: Map<string, Piece[]>
  private readonly drawn = new Map<string, InstancedMesh[]>()
  private readonly tiles = new Map<string, Map<string, Placed[]>>()
  private readonly reach: number
  private last = { x: Infinity, z: Infinity }

  static async load(models: ModelLibrary, daylight: Daylight, reach: number): Promise<StreetFurniture> {
    const materials: Record<string, Material> = {
      light: createGlow(daylight, 0xffd9a0),
      green: createGlow(daylight, 0x3dff8a),
      glass: new MeshLambertMaterial({ color: 0xa9c4c8, transparent: true, opacity: 0.3, depthWrite: false }),
    }
    const loaded = await Promise.all(
      FURNITURE_KINDS.map(async (name) => {
        const own = name === 'pharmacy-cross' ? { light: materials.green } : materials
        return [name, piecesOf(await models.load(name), own, models.material)] as const
      }),
    )
    const pieces = new Map<string, Piece[]>(loaded)
    pieces.get('street-lamp')!.push({ geometry: lampGlowGeometry, material: createLampGlowMaterial(daylight) })
    return new StreetFurniture(pieces, reach)
  }

  private constructor(pieces: Map<string, Piece[]>, reach: number) {
    super()
    this.pieces = pieces
    this.reach = reach
  }

  addTile(tile: string, placements: FurniturePlacements, left: number, top: number) {
    const placed = new Map<string, Placed[]>()
    for (const [model, values] of Object.entries(placements)) {
      const list: Placed[] = []
      for (let i = 0; i < values.length; i += 4) list.push({ x: values[i] + left, y: values[i + 1], z: values[i + 2] + top, heading: values[i + 3] })
      placed.set(model, list)
    }
    this.tiles.set(tile, placed)
    this.last.x = Infinity
  }

  removeTile(tile: string) {
    this.tiles.delete(tile)
    this.last.x = Infinity
  }

  update(x: number, z: number) {
    if (Math.hypot(x - this.last.x, z - this.last.z) < REFRESH_DISTANCE) return
    this.last = { x, z }
    for (const model of FURNITURE_KINDS) {
      const near = [...this.tiles.values()]
        .flatMap((placed) => placed.get(model) ?? [])
        .filter((piece) => Math.hypot(piece.x - x, piece.z - z) < this.reach)
      for (const mesh of this.meshesFor(model, near.length)) {
        near.forEach((piece, i) => placeInstance(mesh, i, piece.x, piece.y, piece.z, piece.heading))
        mesh.count = near.length
        mesh.visible = near.length > 0
        mesh.instanceMatrix.needsUpdate = true
      }
    }
  }

  private meshesFor(model: string, count: number): InstancedMesh[] {
    const known = this.drawn.get(model)
    if (known && count <= known[0].instanceMatrix.count) return known
    for (const mesh of known ?? []) {
      this.remove(mesh)
      mesh.dispose()
    }
    const meshes = this.pieces.get(model)!.map(({ geometry, material }) => {
      const mesh = new InstancedMesh(geometry, material, count + ROOM_TO_GROW)
      mesh.frustumCulled = false
      return mesh
    })
    this.add(...meshes)
    this.drawn.set(model, meshes)
    return meshes
  }
}

function piecesOf(model: Group, materials: Record<string, Material>, plain: Material): Piece[] {
  const pieces: Piece[] = []
  model.traverse((object) => {
    if (object instanceof Mesh) pieces.push({ geometry: object.geometry, material: materials[object.name] ?? plain })
  })
  return pieces
}

function createGlow(daylight: Daylight, color: number): MeshBasicMaterial {
  const glow = new MeshBasicMaterial({ color })
  glow.onBeforeCompile = (shader) => {
    shader.uniforms.night = daylight.night
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform float night;')
      .replace('#include <map_fragment>', 'diffuseColor.rgb *= 0.45 + night * 1.6;')
  }
  return glow
}
