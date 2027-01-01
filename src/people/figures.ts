import {
  BufferAttribute, BufferGeometry, DataTexture, DynamicDrawUsage, FloatType, Group, InstancedBufferAttribute, InstancedMesh,
  Color, type Material, NearestFilter, RGBAFormat, SRGBColorSpace, Texture,
} from 'three'
import { placeInstance } from '../geometry/instances.ts'
import { createFigureMaterial, createFigureShadow } from './figure-material.ts'
import { MotionPlayer, NUMBERS_PER_POSE } from './motion-player.ts'
import type { BodyDetail, MotionName, PeopleData } from './people-file.ts'
import type { Outfit } from './wardrobe.ts'

export interface Pose {
  x: number
  y: number
  z: number
  heading: number
  motion: MotionName
  /** Metres walked since the last frame. */
  travelled: number
  size: number
  /** Where each bone is, for someone who does not follow a motion. Turned like the world, whatever the heading. */
  limbs?: Float32Array
  /** The colour of the light, unless it is daylight. */
  light?: Color
}

interface Eye {
  x: number
  z: number
}

const DETAILED_WITHIN = 18
const NUMBERS_PER_TEXEL = 4
const DAYLIGHT = new Color(1, 1, 1)

/** People who are drawn together, however different they look. */
export class Figures extends Group {
  private readonly data: PeopleData
  private readonly poses: DataTexture
  private readonly bodies: BodyInstances[]
  private readonly outfits: Outfit[] = []
  private readonly players: MotionPlayer[] = []

  constructor(data: PeopleData, count: number) {
    super()
    this.data = data
    const width = NUMBERS_PER_POSE / NUMBERS_PER_TEXEL
    this.poses = new DataTexture(new Float32Array(NUMBERS_PER_POSE * count), width, count, RGBAFormat, FloatType)
    this.poses.minFilter = this.poses.magFilter = NearestFilter
    const picture = new Texture(data.picture)
    picture.colorSpace = SRGBColorSpace
    picture.flipY = false
    picture.anisotropy = 4
    picture.needsUpdate = true
    const materials = { surface: createFigureMaterial(picture, this.poses), shadow: createFigureShadow(this.poses) }
    this.bodies = data.levels.map((level) => new BodyInstances(level, data.people.length, count, materials))
    this.add(...this.bodies)
  }

  dress(i: number, outfit: Outfit) {
    this.outfits[i] = outfit
    this.players[i] = new MotionPlayer(this.data.motions[this.data.people[outfit.person].sex], 'idle', Math.random())
  }

  /** Where each bone of someone was the last time they were drawn. */
  limbsOf(i: number): Float32Array {
    return (this.poses.image.data as Float32Array).subarray(i * NUMBERS_PER_POSE, (i + 1) * NUMBERS_PER_POSE)
  }

  sexOf(i: number): 0 | 1 {
    return this.data.people[this.outfits[i].person].sex
  }

  /** Draws everyone who has a pose. Those near `eye` have more detail. */
  draw(poses: (Pose | undefined)[], seconds: number, eye: Eye) {
    for (const body of this.bodies) body.begin()
    poses.forEach((pose, i) => {
      if (!pose) return
      if (pose.limbs) this.limbsOf(i).set(pose.limbs)
      else {
        this.players[i].advance(pose.motion, seconds, pose.travelled / pose.size)
        this.players[i].write(this.poses.image.data as Float32Array, i * NUMBERS_PER_POSE)
      }
      const isNear = Math.hypot(pose.x - eye.x, pose.z - eye.z) < DETAILED_WITHIN
      this.bodies[isNear ? 0 : 1].show(i, pose, this.outfits[i])
    })
    for (const body of this.bodies) body.end()
    this.poses.needsUpdate = true
  }
}

/** Everyone at one level of detail, with one draw for each model in use. */
class BodyInstances extends Group {
  private readonly meshes: InstancedMesh[]

  constructor(level: BodyDetail, models: number, capacity: number, materials: { surface: Material; shadow: Material }) {
    super()
    const shared = sharedAttributes(level)
    this.meshes = Array.from({ length: models }, (_, model) => {
      const geometry = new BufferGeometry()
      for (const [name, attribute] of Object.entries(shared.attributes)) geometry.setAttribute(name, attribute)
      geometry.setIndex(shared.index)
      geometry.setDrawRange(...level.ranges[model])
      geometry.setAttribute('person', new InstancedBufferAttribute(new Float32Array(capacity), 1).setUsage(DynamicDrawUsage))
      geometry.setAttribute('dye', new InstancedBufferAttribute(new Float32Array(capacity * 4), 4).setUsage(DynamicDrawUsage))
      const mesh = new InstancedMesh(geometry, materials.surface, capacity)
      mesh.customDepthMaterial = materials.shadow
      mesh.instanceMatrix.setUsage(DynamicDrawUsage)
      mesh.castShadow = true
      mesh.frustumCulled = false
      return mesh
    })
    this.add(...this.meshes)
  }

  begin() {
    for (const mesh of this.meshes) mesh.count = 0
  }

  show(person: number, { x, y, z, heading, size, limbs, light = DAYLIGHT }: Pose, outfit: Outfit) {
    const mesh = this.meshes[outfit.person]
    const i = mesh.count++
    // The models face +z, and headings turn from +x towards +z.
    placeInstance(mesh, i, x, y, z, limbs ? 0 : heading - Math.PI / 2, size)
    mesh.setColorAt(i, light)
    mesh.geometry.getAttribute('person').setX(i, person)
    mesh.geometry.getAttribute('dye').setXYZW(i, ...outfit.dye)
  }

  end() {
    for (const mesh of this.meshes) {
      mesh.visible = mesh.count > 0
      if (!mesh.visible) continue
      mesh.instanceMatrix.needsUpdate = true
      mesh.instanceColor!.needsUpdate = true
      mesh.geometry.getAttribute('person').needsUpdate = true
      mesh.geometry.getAttribute('dye').needsUpdate = true
    }
  }
}

function sharedAttributes({ position, normal, uv, skin, index }: BodyDetail) {
  const count = position.length / 4
  const [points, kinds, normals] = [new Int16Array(count * 3), new Uint8Array(count), new Int8Array(count * 3)]
  for (let i = 0; i < count; i++) {
    points.set(position.subarray(i * 4, i * 4 + 3), i * 3)
    normals.set(normal.subarray(i * 4, i * 4 + 3), i * 3)
    kinds[i] = position[i * 4 + 3]
  }
  return {
    attributes: {
      position: new BufferAttribute(points, 3, true),
      normal: new BufferAttribute(normals, 3, true),
      uv: new BufferAttribute(uv, 2, true),
      skin: new BufferAttribute(skin, 4),
      kind: new BufferAttribute(kinds, 1),
    },
    index: new BufferAttribute(index, 1),
  }
}
