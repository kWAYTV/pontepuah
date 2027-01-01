import { DataTexture, LinearMipmapLinearFilter, MeshLambertMaterial, SRGBColorSpace, Texture } from 'three'
import { TILE_SIZE } from '../../city-format/area.ts'
import { noiseTexture } from '../geometry/noise-texture.ts'
import type { Daylight } from '../sky/daylight.ts'
import type { Cellars } from '../landmarks/cellars.ts'
import type { SurfacePlan } from './lay-surfaces.ts'
import { PAVING } from './paving-shader.ts'
import {
  GROUND_COLOR,
  GROUND_FRAGMENT_DECLARATIONS,
  GROUND_REFLECTION,
  GROUND_VERTEX,
  GROUND_VERTEX_DECLARATIONS,
} from './ground-shader.ts'

export class GroundMaterial extends MeshLambertMaterial {
  private readonly textures: Texture[]

  constructor(land: ImageBitmap, surfaces: ImageBitmap, plan: SurfacePlan, daylight: Daylight, cellars: Cellars, anisotropy: number) {
    super()
    const landMap = textureOf(land)
    landMap.colorSpace = SRGBColorSpace
    const surfaceMap = textureOf(surfaces)
    surfaceMap.anisotropy = anisotropy
    const cells = Math.sqrt(plan.length / 4)
    const planMap = new DataTexture(plan, cells, cells)
    planMap.needsUpdate = true
    this.textures = [landMap, surfaceMap, planMap]
    const noiseMap = noiseTexture()

    this.onBeforeCompile = (shader) => {
      Object.assign(shader.uniforms, {
        landMap: { value: landMap },
        surfaceMap: { value: surfaceMap },
        planMap: { value: planMap },
        noiseMap: { value: noiseMap },
        wetness: daylight.wetness,
        horizonColor: daylight.horizonColor,
        skyColor: daylight.skyColor,
      })
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', `#include <common>\n#define TILE_SIZE ${TILE_SIZE.toFixed(1)}\n${GROUND_VERTEX_DECLARATIONS}`)
        .replace('#include <begin_vertex>', `#include <begin_vertex>\n${GROUND_VERTEX}`)
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', `#include <common>\n#define TILE_SIZE ${TILE_SIZE.toFixed(1)}\n${GROUND_FRAGMENT_DECLARATIONS}\n${PAVING}`)
        .replace('#include <map_fragment>', `${openOver(cellars)}\n${GROUND_COLOR}`)
        .replace('#include <emissivemap_fragment>', GROUND_REFLECTION)
    }
  }

  override customProgramCacheKey(): string {
    return 'ground'
  }

  override dispose() {
    for (const texture of this.textures) {
      if (texture.image instanceof ImageBitmap) texture.image.close()
      texture.dispose()
    }
    super.dispose()
  }
}

/** Leaves no ground over the rooms below the street. */
function openOver({ sides }: Cellars): string {
  return sides
    .map((cellar) => cellar.map(({ x, y, z }) => `dot(vec3(vWorldXZ, 1.0), vec3(${[x, y, z].map((value) => value.toFixed(4)).join(', ')})) > 0.0`).join(' && '))
    .map((isInside) => `if (${isInside}) discard;`)
    .join('\n')
}

function textureOf(image: ImageBitmap): Texture {
  const texture = new Texture(image)
  texture.flipY = false
  texture.minFilter = LinearMipmapLinearFilter
  texture.needsUpdate = true
  return texture
}
