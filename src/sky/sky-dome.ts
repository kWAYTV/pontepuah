import { BackSide, Mesh, ShaderMaterial, SphereGeometry } from 'three'
import { noiseTexture } from '../geometry/noise-texture.ts'
import type { Daylight } from './daylight.ts'

const VERTEX = /* glsl */ `
varying vec3 vDirection;
void main() {
  vDirection = position;
  gl_Position = projectionMatrix * mat4(mat3(viewMatrix)) * vec4(position, 1.0);
  gl_Position.z = gl_Position.w;
}
`

const FRAGMENT = /* glsl */ `
#include <common>
uniform sampler2D noiseMap;
uniform vec3 horizonColor;
uniform vec3 skyColor;
uniform float night;
uniform float wetness;
uniform float time;
varying vec3 vDirection;
void main() {
  vec3 direction = normalize(vDirection);
  float height = max(direction.y, 0.0);
  vec3 color = mix(horizonColor, skyColor, 1.0 - exp(-height * 5.0));
  vec2 overhead = direction.xz / (height + 0.12);
  float cloud = texture2D(noiseMap, overhead * 0.045 + time * 0.0012).r * 0.6 + texture2D(noiseMap, overhead * 0.05 - time * 0.0008).g * 0.4;
  float cover = smoothstep(0.52 - wetness * 0.3, 0.8, cloud) * smoothstep(0.03, 0.2, height);
  color = mix(color, mix(horizonColor, vec3(1.0), 0.5 * (1.0 - night) * (1.0 - wetness)), cover * 0.6);
  vec2 grid = floor(direction.xz / (height + 0.3) * 190.0);
  float star = step(0.9975, fract(sin(dot(grid, vec2(12.9898, 78.233))) * 43758.5453));
  color += star * night * (1.0 - cover) * (1.0 - wetness) * smoothstep(0.1, 0.4, height) * 0.7;
  gl_FragColor = vec4(color, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`

export class SkyDome extends Mesh<SphereGeometry, ShaderMaterial> {
  constructor(daylight: Daylight) {
    super(
      new SphereGeometry(1, 24, 16),
      new ShaderMaterial({
        vertexShader: VERTEX,
        fragmentShader: FRAGMENT,
        side: BackSide,
        depthWrite: false,
        uniforms: {
          noiseMap: { value: noiseTexture() },
          horizonColor: daylight.horizonColor,
          skyColor: daylight.skyColor,
          night: daylight.night,
          wetness: daylight.wetness,
          time: { value: 0 },
        },
      }),
    )
    this.frustumCulled = false
    this.renderOrder = 1
  }

  update(seconds: number) {
    this.material.uniforms.time.value += seconds
  }
}
