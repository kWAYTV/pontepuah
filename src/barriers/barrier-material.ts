import { DoubleSide, MeshLambertMaterial } from 'three'
import { noiseTexture } from '../geometry/noise-texture.ts'

/** Colors barriers and cuts the gaps between the bars of fences and railings. */
export function createBarrierMaterial(): MeshLambertMaterial {
  const material = new MeshLambertMaterial({ vertexColors: true, side: DoubleSide })
  material.onBeforeCompile = (shader) => {
    shader.uniforms.noiseMap = { value: noiseTexture() }
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nattribute vec2 bars;\nvarying vec2 vBars;\nvarying vec3 vPlace;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvBars = bars;\nvPlace = (modelMatrix * vec4(position, 1.0)).xyz;')
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform sampler2D noiseMap;\nvarying vec2 vBars;\nvarying vec3 vPlace;')
      .replace('#include <color_fragment>', BARRIER_COLOR)
  }
  return material
}

/** Bars get thicker with distance, so they thin out evenly instead of flickering. */
const BARRIER_COLOR = /* glsl */ `
diffuseColor.rgb *= pow(vColor.rgb, vec3(2.2));
if (vBars.y >= 0.0) {
  float blur = fwidth(vBars.x);
  float post = step(abs(fract(vBars.x / 2.0) - 0.5) * 2.0, 0.035 + blur * 0.5);
  float bar = step(abs(fract(vBars.x / 0.13) - 0.5) * 0.13, 0.011 + blur * 0.4);
  float rail = max(step(0.94, vBars.y), step(abs(vBars.y - 0.1), 0.02));
  if (max(max(post, rail), bar) < 0.5) discard;
} else {
  float grain = texture2D(noiseMap, vec2(vPlace.x + vPlace.z, vPlace.y) / 3.0).r;
  float course = smoothstep(0.42, 0.5, abs(fract(vPlace.y / 0.38) - 0.5)) * (1.0 - smoothstep(0.05, 0.25, fwidth(vPlace.y)));
  diffuseColor.rgb *= 0.72 + grain * 0.5 - course * 0.16;
}
`
