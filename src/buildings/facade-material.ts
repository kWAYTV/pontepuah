import { MeshLambertMaterial } from 'three'
import { noiseTexture } from '../geometry/noise-texture.ts'
import type { Daylight } from '../sky/daylight.ts'
import {
  FACADE_COLOR,
  FACADE_FRAGMENT_DECLARATIONS,
  FACADE_GLOW,
  FACADE_VERTEX,
  FACADE_VERTEX_DECLARATIONS,
} from './facade-shader.ts'

/** Draws windows, doors, balconies, shopfronts and roof tiles without a single image. */
export function createFacadeMaterial(daylight: Daylight): MeshLambertMaterial {
  const material = new MeshLambertMaterial()
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, {
      noiseMap: { value: noiseTexture() },
      night: daylight.night,
      horizonColor: daylight.horizonColor,
      skyColor: daylight.skyColor,
    })
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', `#include <common>\n${FACADE_VERTEX_DECLARATIONS}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\n${FACADE_VERTEX}`)
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>\n${FACADE_FRAGMENT_DECLARATIONS}`)
      .replace('#include <map_fragment>', FACADE_COLOR)
      .replace('#include <emissivemap_fragment>', FACADE_GLOW)
  }
  return material
}
