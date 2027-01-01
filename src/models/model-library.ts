import { type Group, type Material, Mesh, MeshBasicMaterial, MeshLambertMaterial, type MeshStandardMaterial, type Texture } from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'

/** Models made in Blender. They share two materials because their colours are in the vertices, except for the murals. */
export class ModelLibrary {
  readonly material = new MeshLambertMaterial({ vertexColors: true })
  /** For rooms, whose colours already have the light of their lamps. */
  private readonly litMaterial = new MeshBasicMaterial({ vertexColors: true })
  private readonly loader = new GLTFLoader()
  private readonly models = new Map<string, Promise<Group>>()

  load(name: string): Promise<Group> {
    const known = this.models.get(name)
    if (known) return known
    const loading = this.read(name, this.material)
    this.models.set(name, loading)
    return loading
  }

  loadLit(name: string): Promise<Group> {
    return this.read(name, this.litMaterial)
  }

  private async read(name: string, material: Material): Promise<Group> {
    const { scene } = await this.loader.loadAsync(`${import.meta.env.BASE_URL}models/${name}.glb?v=${__CITY_VERSION__}`)
    scene.updateMatrixWorld(true)
    scene.traverse((object) => {
      if (!(object instanceof Mesh)) return
      object.geometry.applyMatrix4(object.matrixWorld)
      const { map } = object.material as MeshStandardMaterial
      object.material = map ? paintingOf(map, material === this.litMaterial) : material
      object.castShadow = object.receiveShadow = material === this.material
    })
    scene.traverse((object) => {
      object.position.set(0, 0, 0)
      object.rotation.set(0, 0, 0)
      object.scale.set(1, 1, 1)
    })
    return scene
  }
}

function paintingOf(map: Texture, isLit: boolean): Material {
  return isLit ? new MeshBasicMaterial({ map }) : new MeshLambertMaterial({ map })
}
