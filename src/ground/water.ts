import { Mesh, PlaneGeometry, ShaderMaterial, UniformsLib, UniformsUtils } from 'three'
import { WATER_LEVEL } from '../../city-format/area.ts'
import { noiseTexture } from '../geometry/noise-texture.ts'
import type { Daylight } from '../sky/daylight.ts'

const SIZE = 9000

const VERTEX = /* glsl */ `
#include <common>
#include <fog_pars_vertex>
varying vec3 vWorld;
void main() {
  vec4 world = modelMatrix * vec4(position, 1.0);
  vWorld = world.xyz;
  vec4 mvPosition = viewMatrix * world;
  gl_Position = projectionMatrix * mvPosition;
  #include <fog_vertex>
}
`

const FRAGMENT = /* glsl */ `
#include <common>
#include <fog_pars_fragment>
uniform sampler2D noiseMap;
uniform vec3 horizonColor;
uniform vec3 skyColor;
uniform float night;
uniform float time;
varying vec3 vWorld;
void main() {
  vec2 a = texture2D(noiseMap, vWorld.xz / 37.0 + time * vec2(0.011, 0.007)).rg;
  vec2 b = texture2D(noiseMap, vWorld.xz / 13.0 - time * vec2(0.013, 0.017)).rg;
  vec3 view = normalize(cameraPosition - vWorld);
  vec3 normal = normalize(vec3((a.x + b.x - 1.0) * 0.22, 1.0, (a.y + b.y - 1.0) * 0.22));
  float fresnel = 0.04 + 0.96 * pow(1.0 - max(dot(view, normal), 0.0), 4.0);
  vec3 deep = vec3(0.028, 0.075, 0.075) * (1.0 - night * 0.85);
  gl_FragColor = vec4(mix(deep, mix(horizonColor, skyColor, 0.35), fresnel), 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
}
`

/** The ría and the Lérez, which is tidal all the way through the city. */
export class Water extends Mesh<PlaneGeometry, ShaderMaterial> {
  constructor(daylight: Daylight) {
    const material = new ShaderMaterial({
      vertexShader: VERTEX,
      fragmentShader: FRAGMENT,
      fog: true,
      uniforms: { ...UniformsUtils.clone(UniformsLib.fog), time: { value: 0 } },
    })
    Object.assign(material.uniforms, {
      noiseMap: { value: noiseTexture() },
      horizonColor: daylight.horizonColor,
      skyColor: daylight.skyColor,
      night: daylight.night,
    })
    super(new PlaneGeometry(SIZE, SIZE).rotateX(-Math.PI / 2), material)
    this.position.y = WATER_LEVEL
  }

  update(seconds: number) {
    this.material.uniforms.time.value += seconds
  }
}
