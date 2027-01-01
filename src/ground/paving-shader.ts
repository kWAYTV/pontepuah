import { SURFACE_KINDS, type SurfaceKind } from '../../city-format/city.ts'

/** The color of each surface, where `laid` is the position measured along the street and across it, in metres. */
const COLORS: Record<SurfaceKind, string> = {
  asphalt: /* glsl */ `
    return vec3(0.082, 0.083, 0.088) * (0.8 + coarse.g * 0.3 + grain * 0.35);`,
  tiles: /* glsl */ `
    float shade = 0.9 + 0.14 * pieceShade(floor(laid / 0.4));
    float joints = max(joint(laid.x, pixel.x, 0.4, 0.008), joint(laid.y, pixel.y, 0.4, 0.008));
    float grooves = max(joint(laid.x, pixel.x, 0.1, 0.006), joint(laid.y, pixel.y, 0.1, 0.006));
    return vec3(0.37, 0.345, 0.32) * shade * (0.8 + coarse.g * 0.2 + grain * 0.15) * (1.0 - 0.42 * joints - 0.2 * grooves);`,
  slabs: /* glsl */ `
    float course = floor(laid.y / 0.6);
    vec2 bonded = vec2(laid.x + 0.45 * mod(course, 2.0), laid.y);
    float shade = 0.84 + 0.26 * pieceShade(vec2(floor(bonded.x / 0.9), course));
    float joints = max(joint(bonded.x, pixel.x, 0.9, 0.011), joint(bonded.y, pixel.y, 0.6, 0.011));
    return vec3(0.42, 0.39, 0.345) * shade * (0.78 + coarse.g * 0.2 + grain * 0.25) * (1.0 - 0.5 * joints);`,
  sett: /* glsl */ `
    float course = floor(laid.y / 0.13);
    vec2 bonded = vec2(laid.x + 0.1 * mod(course, 2.0), laid.y);
    float shade = 0.72 + 0.5 * pieceShade(vec2(floor(bonded.x / 0.2), course));
    float joints = max(joint(bonded.x, pixel.x, 0.2, 0.014), joint(bonded.y, pixel.y, 0.13, 0.014));
    return vec3(0.29, 0.275, 0.25) * shade * (0.8 + coarse.g * 0.25 + grain * 0.2) * (1.0 - 0.6 * joints);`,
  concrete: /* glsl */ `
    float joints = joint(laid.x, pixel.x, 5.0, 0.012);
    return vec3(0.33, 0.325, 0.31) * (0.78 + coarse.g * 0.28 + grain * 0.14) * (1.0 - 0.4 * joints);`,
  gravel: /* glsl */ `
    return vec3(0.42, 0.355, 0.255) * (0.68 + coarse.g * 0.25 + grain * 0.5);`,
  earth: /* glsl */ `
    return vec3(0.25, 0.185, 0.115) * (0.6 + coarse.g * 0.5 + grain * 0.5);`,
  wood: /* glsl */ `
    float shade = 0.78 + 0.35 * pieceShade(vec2(floor(laid.x / 0.15), 0.0));
    return vec3(0.33, 0.235, 0.145) * shade * (0.8 + grain * 0.3) * (1.0 - 0.7 * joint(laid.x, pixel.x, 0.15, 0.008));`,
}

export const PAVING = /* glsl */ `
/** The plan keeps a quarter turn in 256 steps. */
vec2 alongStreet(vec2 position, float quarterTurn) {
  float angle = quarterTurn * 255.0 / 256.0 * 1.5707963;
  vec2 along = vec2(cos(angle), sin(angle));
  return vec2(dot(position, along), dot(position, vec2(-along.y, along.x)));
}

vec2 square(vec2 value) {
  return value * value;
}

/** A line every so many metres, and half its width. Lines too thin to draw fade into their average. */
float joint(float position, float pixel, float size, float halfWidth) {
  float distance = abs(fract(position / size + 0.5) - 0.5) * size;
  float sharp = 1.0 - smoothstep(halfWidth, halfWidth + pixel, distance);
  return mix(sharp * min(halfWidth * 2.0 / pixel + 0.35, 1.0), halfWidth * 2.0 / size, smoothstep(0.25, 0.6, pixel / size));
}

float pieceShade(vec2 piece) {
  vec3 mixed = fract(vec3(mod(piece, 289.0).xyx) * 0.1031);
  mixed += dot(mixed, mixed.yzx + 33.33);
  return fract((mixed.x + mixed.y) * mixed.z);
}

/** The pixel is how much of the street fits in one, along it and across it. */
vec3 surfaceColor(int surface, vec2 laid, vec2 pixel, vec3 coarse, float grain) {
${SURFACE_KINDS.map((kind, code) => `  if (surface == ${code}) {${COLORS[kind]}\n  }`).join('\n')}
  return vec3(0.1);
}
`
