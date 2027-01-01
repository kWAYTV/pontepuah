export const GROUND_VERTEX_DECLARATIONS = /* glsl */ `
varying vec2 vTile;
varying vec2 vWorldXZ;
varying float vGroundY;
`

export const GROUND_VERTEX = /* glsl */ `
vTile = position.xz / TILE_SIZE;
vec4 groundPoint = modelMatrix * vec4(position, 1.0);
vWorldXZ = groundPoint.xz;
vGroundY = groundPoint.y;
`

export const GROUND_FRAGMENT_DECLARATIONS = /* glsl */ `
uniform sampler2D landMap;
uniform sampler2D surfaceMap;
uniform sampler2D planMap;
uniform sampler2D noiseMap;
uniform float wetness;
uniform vec3 horizonColor;
uniform vec3 skyColor;
varying vec2 vTile;
varying vec2 vWorldXZ;
varying float vGroundY;

/** Kerbs are this high, in metres, and too small to see beyond some distance. */
const float KERB = 0.13;
const float KERBS_FADE = 30.0;
const float KERBS_END = 50.0;

/** Averages its neighbours, which turns the pixels of the texture into smooth edges. */
vec3 surfacesAt(vec2 tile) {
  vec2 texel = 0.6 / vec2(textureSize(surfaceMap, 0));
  return 0.25 * (
    texture2D(surfaceMap, tile + texel).rgb +
    texture2D(surfaceMap, tile - texel).rgb +
    texture2D(surfaceMap, tile + vec2(texel.x, -texel.y)).rgb +
    texture2D(surfaceMap, tile + vec2(-texel.x, texel.y)).rgb
  );
}

/** Reads the paint through a cubic filter, which keeps lines thinner than a pixel straight. */
float paintAt(vec2 tile) {
  vec2 size = vec2(textureSize(surfaceMap, 0));
  vec2 at = tile * size - 0.5;
  vec2 f = fract(at);
  vec2 corner = floor(at);
  vec2 w0 = (1.0 - f) * (1.0 - f) * (1.0 - f) / 6.0;
  vec2 w1 = (4.0 - 6.0 * f * f + 3.0 * f * f * f) / 6.0;
  vec2 w3 = f * f * f / 6.0;
  vec2 low = w0 + w1;
  vec2 a = (corner - 0.5 + w1 / low) / size;
  vec2 b = (corner + 1.5 + w3 / (1.0 - low)) / size;
  return mix(
    mix(texture2D(surfaceMap, b).b, texture2D(surfaceMap, vec2(a.x, b.y)).b, low.x),
    mix(texture2D(surfaceMap, vec2(b.x, a.y)).b, texture2D(surfaceMap, a).b, low.x),
    low.y);
}

bool isPavement(vec3 surfaces) {
  return surfaces.r < 0.5 && surfaces.r + surfaces.g > 0.62;
}

/** The surface of the yard, which the cells at its edge may lack. */
int yardAround(vec2 tile) {
  vec2 cell = 1.0 / vec2(textureSize(planMap, 0));
  float surface = 0.0;
  for (int i = 0; i < 4; i++) surface = max(surface, texture2D(planMap, tile + cell * (vec2(i & 1, i >> 1) * 2.0 - 1.0)).a);
  return int(surface * 255.0 + 0.5) - 1;
}
`

export const GROUND_COLOR = /* glsl */ `
// Pavements are drawn higher than the road: the eye meets them closer to itself, or meets the side of the kerb.
vec3 toEye = cameraPosition - vec3(vWorldXZ.x, vGroundY, vWorldXZ.y);
float kerbHeight = KERB * (1.0 - smoothstep(KERBS_FADE, KERBS_END, length(toEye)));
vec2 lean = toEye.xz / max(toEye.y, 0.2) * kerbHeight;
lean *= min(1.0, 0.7 / max(length(lean), 0.001));
vec3 surfaces = surfacesAt(vTile);
vec3 raised = surfacesAt(vTile + lean / TILE_SIZE);
bool isRaised = isPavement(raised);
float kerbSide = !isRaised && isPavement(surfaces) && raised.r >= 0.5 ? 1.0 : 0.0;
vec2 spot = vWorldXZ;
vec2 tile = vTile;
if (isRaised) {
  surfaces = raised;
  spot += lean;
  tile += lean / TILE_SIZE;
}
vec3 coarse = texture2D(noiseMap, spot / 61.0).rgb;
vec3 fine = texture2D(noiseMap, spot / 3.7).rgb;
float grain = fine.b * 0.6 + fine.g * 0.4;

vec3 land = texture2D(landMap, tile).rgb;
land *= 0.72 + coarse.r * 0.28 + coarse.g * 0.16 + grain * 0.22;

float asphalt = smoothstep(0.42, 0.58, surfaces.r);
float paving = smoothstep(0.42, 0.58, surfaces.g);
float isPavementBeside = smoothstep(0.55, 0.7, surfaces.r + surfaces.g);
float kerb = smoothstep(0.34, 0.37, surfaces.r) * (1.0 - smoothstep(0.49, 0.52, surfaces.r)) * isPavementBeside;
float gutter = smoothstep(0.5, 0.53, surfaces.r) * (1.0 - smoothstep(0.56, 0.66, surfaces.r)) * isPavementBeside;

vec4 plan = texture2D(planMap, tile);
vec2 laid = alongStreet(spot, plan.b);
vec2 pixel = max(sqrt(square(alongStreet(dFdx(vWorldXZ), plan.b)) + square(alongStreet(dFdy(vWorldXZ), plan.b))), 0.0001);
// Paint fades out around its edge, which is at 0.6 after the filter. From afar only its average is left.
float paint = paintAt(tile);
float marking = mix(smoothstep(0.55, 0.65, paint), paint * paint * 0.7, smoothstep(0.12, 0.5, max(pixel.x, pixel.y)));
marking *= smoothstep(0.82, 0.95, surfaces.r) * (0.8 + 0.2 * step(0.3, grain));
int walking = int(plan.r * 255.0 + 0.5);
int roadway = int(plan.g * 255.0 + 0.5);

// Nobody lays concrete on a steep bank: grass grows there.
vec3 facing = normalize(cross(dFdx(toEye), dFdy(toEye)));
float hard = smoothstep(0.42, 0.58, surfaces.b) * (1.0 - asphalt) * smoothstep(0.91, 0.95, abs(facing.y));
int yard = yardAround(tile);

vec3 ground = land;
if (hard > 0.0 && yard >= 0) ground = mix(ground, surfaceColor(yard, laid, pixel, coarse, grain), hard);
if (paving > 0.0 && asphalt < 1.0) ground = mix(ground, surfaceColor(walking, laid, pixel, coarse, grain), paving);
if (asphalt > 0.0) ground = mix(ground, surfaceColor(roadway, laid, pixel, coarse, grain), asphalt);
ground = mix(ground, vec3(0.47, 0.455, 0.42) * (0.85 + grain * 0.2) * (1.0 - 0.45 * joint(laid.x, pixel.x, 1.0, 0.012)), kerb);
ground *= 1.0 - gutter * 0.5;
ground = mix(ground, vec3(0.72), marking);
ground = mix(ground, vec3(0.3, 0.29, 0.27) * (0.8 + grain * 0.3), kerbSide);
ground *= 1.0 - wetness * 0.38 * max(max(asphalt, paving), hard);
diffuseColor.rgb = ground;
`

/** Puddles mirror the sky, broken up near the horizon by the buildings around. */
export const GROUND_REFLECTION = /* glsl */ `
vec3 fromEye = normalize(vec3(vWorldXZ.x, vGroundY, vWorldXZ.y) - cameraPosition);
hard = max(max(asphalt, paving), hard);
float puddle = smoothstep(0.56, 0.66, coarse.g * 0.7 + coarse.r * 0.3) * wetness * hard;
float film = wetness * hard * 0.3;
float grazing = pow(1.0 - clamp(-fromEye.y, 0.0, 1.0), 4.0);
float skyline = 0.12 + 0.16 * texture2D(noiseMap, vec2(atan(fromEye.z, fromEye.x) * 0.6, 0.3)).r;
vec3 mirroredSky = mix(horizonColor, skyColor, smoothstep(0.0, 0.6, -fromEye.y)) * mix(0.3, 1.0, smoothstep(skyline - 0.05, skyline + 0.05, -fromEye.y));
float dryShine = 0.05 * hard * grazing;
totalEmissiveRadiance += mirroredSky * ((puddle + film) * (0.06 + 0.8 * grazing) + dryShine);
`
