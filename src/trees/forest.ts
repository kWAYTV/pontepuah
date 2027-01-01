import { type BufferGeometry, Color, DoubleSide, Group, type InstancedMesh, MeshLambertMaterial } from 'three'
import type { TreeKind } from '../../city-format/city.ts'
import { instancesOf, placeInstance } from '../geometry/instances.ts'
import { seededRandom } from '../geometry/random.ts'
import { leafTexture } from './leaf-texture.ts'
import { type TreeDetail, treeGeometry } from './tree-geometry.ts'
import type { TreePlacements } from './tree-placement.ts'

const KINDS: TreeKind[] = ['broadleaf', 'eucalyptus', 'pine']

/** The trees of a tile, which are simpler when seen from far away. */
export class Grove extends Group {
  private readonly near: Group
  private readonly far: Group

  constructor(near: Group, far: Group) {
    super()
    this.near = near
    this.far = far
    this.add(near, far)
  }

  showDetails(isNear: boolean) {
    this.near.visible = isNear
    this.far.visible = !isNear
  }
}

export class Forest {
  private readonly material = createLeafMaterial()
  private readonly near: Record<TreeKind, BufferGeometry>
  private readonly far: Record<TreeKind, BufferGeometry>

  constructor(detail: TreeDetail) {
    this.near = geometriesFor(detail)
    this.far = geometriesFor('distant')
  }

  plant(placements: TreePlacements): Grove {
    const grove = new Grove(this.stand(placements, this.near), this.stand(placements, this.far))
    grove.showDetails(false)
    return grove
  }

  private stand(placements: TreePlacements, geometries: Record<TreeKind, BufferGeometry>): Group {
    const trees = new Group()
    for (const [kind, values] of Object.entries(placements)) {
      const mesh = instancesOf(geometries[kind as TreeKind], this.material, values, placeTree)
      mesh.castShadow = true
      trees.add(mesh)
    }
    return trees
  }
}

const color = new Color()

function placeTree(target: InstancedMesh, i: number, x: number, y: number, z: number, height: number) {
  placeInstance(target, i, x, y - 0.1, z, seededRandom(x, z) * Math.PI * 2, height)
  const light = 0.8 + seededRandom(z, x) * 0.4
  target.setColorAt(i, color.setRGB(light * (0.85 + seededRandom(x, z + 1) * 0.35), light, light * 0.95))
}

function geometriesFor(detail: TreeDetail): Record<TreeKind, BufferGeometry> {
  return Object.fromEntries(KINDS.map((kind) => [kind, treeGeometry(kind, detail)])) as Record<TreeKind, BufferGeometry>
}

function createLeafMaterial(): MeshLambertMaterial {
  const material = new MeshLambertMaterial({ vertexColors: true, map: leafTexture(), alphaTest: 0.4, side: DoubleSide })
  material.onBeforeCompile = (shader) => {
    // Leaves are lit the same from both sides.
    shader.fragmentShader = shader.fragmentShader.replace(
      '#include <normal_fragment_begin>',
      'vec3 normal = normalize(vNormal);\nvec3 nonPerturbedNormal = normal;',
    )
  }
  return material
}
