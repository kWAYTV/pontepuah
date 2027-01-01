import { BufferAttribute, BufferGeometry, Mesh, MeshLambertMaterial, Vector4 } from 'three'
import { HALF_SIZE, TILE_SIZE, tileOrigin, WATER_LEVEL } from '../../city-format/area.ts'
import { gridIndex } from './ground-geometry.ts'
import type { Terrain } from './terrain.ts'

const BELOW_TILES = 1.5
const HILLS = [0.13, 0.19, 0.075]
const LOWLAND = [0.25, 0.26, 0.17]

/** Distant hills, cut away where detailed tiles are loaded. */
export class Horizon extends Mesh<BufferGeometry, MeshLambertMaterial> {
  private readonly hole = { value: new Vector4() }

  constructor(terrain: Terrain) {
    super(horizonGeometry(terrain), new MeshLambertMaterial({ vertexColors: true }))
    this.material.onBeforeCompile = (shader) => {
      shader.uniforms.hole = this.hole
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', '#include <common>\nvarying vec2 vGround;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvGround = position.xz;')
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', '#include <common>\nuniform vec4 hole;\nvarying vec2 vGround;')
        .replace(
          '#include <map_fragment>',
          'if (all(greaterThan(vGround, hole.xy)) && all(lessThan(vGround, hole.zw))) discard;',
        )
    }
  }

  /** Tiles from the first to the last are drawn in detail. */
  cutAway(firstColumn: number, firstRow: number, lastColumn: number, lastRow: number) {
    this.hole.value.set(
      tileOrigin(firstColumn),
      tileOrigin(firstRow),
      tileOrigin(lastColumn) + TILE_SIZE,
      tileOrigin(lastRow) + TILE_SIZE,
    )
  }
}

function horizonGeometry({ horizon, horizonPerSide }: Terrain): BufferGeometry {
  const cell = (HALF_SIZE * 2) / (horizonPerSide - 1)
  const positions: number[] = []
  const colors: number[] = []
  horizon.forEach((height, i) => {
    const column = i % horizonPerSide
    const row = Math.floor(i / horizonPerSide)
    positions.push(column * cell - HALF_SIZE, height - BELOW_TILES, row * cell - HALF_SIZE)
    const slope = Math.min(Math.max((height - 25) / 60, 0), 1)
    colors.push(...LOWLAND.map((value, k) => (height < WATER_LEVEL ? 0.1 : value + (HILLS[k] - value) * slope)))
  })
  const geometry = new BufferGeometry()
  geometry.setAttribute('position', new BufferAttribute(Float32Array.from(positions), 3))
  geometry.setAttribute('color', new BufferAttribute(Float32Array.from(colors), 3))
  geometry.setIndex(new BufferAttribute(gridIndex(horizon, horizonPerSide), 1))
  geometry.computeVertexNormals()
  return geometry
}
