import { type Material, MeshLambertMaterial } from 'three'
import type { Daylight } from '../sky/daylight.ts'

interface Finish {
  /** How much sky it mirrors looking straight at it. */
  mirror: number
  glow?: [red: number, green: number, blue: number]
}

const FINISHES: Record<string, Finish> = {
  paint: { mirror: 0.07 },
  glass: { mirror: 0.16 },
  details: { mirror: 0.03 },
  headlights: { mirror: 0.2, glow: [2.4, 2.2, 1.8] },
  taillights: { mirror: 0.12, glow: [1.5, 0.05, 0.03] },
}

/** Paint, glass and lamps, which mirror the sky above and the dark street below. */
export function vehicleMaterials(daylight: Daylight): Map<string, Material> {
  return new Map(Object.entries(FINISHES).map(([part, finish]) => [part, createMaterial(finish, daylight)]))
}

function createMaterial({ mirror, glow = [0, 0, 0] }: Finish, daylight: Daylight): Material {
  const material = new MeshLambertMaterial({ vertexColors: true })
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, {
      mirrorStrength: { value: mirror },
      lampGlow: { value: glow },
      night: daylight.night,
      horizonColor: daylight.horizonColor,
      skyColor: daylight.skyColor,
    })
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>\n${DECLARATIONS}`)
      .replace('#include <emissivemap_fragment>', REFLECTION)
  }
  return material
}

const DECLARATIONS = /* glsl */ `
uniform float mirrorStrength;
uniform vec3 lampGlow;
uniform float night;
uniform vec3 horizonColor;
uniform vec3 skyColor;
`

const REFLECTION = /* glsl */ `
vec3 toEye = normalize(vViewPosition);
vec3 faceNormal = normalize(vNormal);
vec3 mirrored = inverseTransformDirection(reflect(-toEye, faceNormal), viewMatrix);
float edge = pow(1.0 - clamp(dot(toEye, faceNormal), 0.0, 1.0), 4.0);
vec3 above = mix(horizonColor, skyColor, smoothstep(0.1, 0.8, mirrored.y));
vec3 street = vec3(0.05, 0.048, 0.045) * (1.0 - night * 0.8);
vec3 surroundings = mix(street, above, smoothstep(-0.02, 0.12, mirrored.y));
totalEmissiveRadiance += surroundings * (mirrorStrength + 0.55 * edge * step(0.05, mirrorStrength));
totalEmissiveRadiance += lampGlow * smoothstep(0.3, 0.7, night);
`
