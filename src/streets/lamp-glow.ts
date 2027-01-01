import { AdditiveBlending, CircleGeometry, ShaderMaterial } from 'three'
import type { Daylight } from '../sky/daylight.ts'

const RADIUS = 7

/** The pool of light under a street lamp. Cheaper than hundreds of real lights. */
export const lampGlowGeometry = new CircleGeometry(RADIUS, 20).rotateX(-Math.PI / 2).translate(0.6, 0.12, 0)

export function createLampGlowMaterial(daylight: Daylight): ShaderMaterial {
  return new ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: AdditiveBlending,
    polygonOffset: true,
    polygonOffsetFactor: -4,
    polygonOffsetUnits: -40,
    uniforms: { night: daylight.night },
    vertexShader: /* glsl */ `
      varying vec2 vFromLamp;
      void main() {
        vFromLamp = uv * 2.0 - 1.0;
        gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.0);
      }`,
    fragmentShader: /* glsl */ `
      uniform float night;
      varying vec2 vFromLamp;
      void main() {
        float light = pow(max(1.0 - length(vFromLamp), 0.0), 1.7);
        gl_FragColor = vec4(vec3(1.0, 0.68, 0.36) * light * night * 0.42, 1.0);
      }`,
  })
}
