export const SHOP_VERTEX_DECLARATIONS = /* glsl */ `
attribute vec4 tint;
attribute vec4 part;
attribute vec4 place;
varying vec3 vTint;
flat varying vec4 vPart;
varying vec2 vPlace;
flat varying vec2 vShopSize;
varying vec3 vWorld;
flat varying vec3 vOutward;
`

export const SHOP_VERTEX = /* glsl */ `
vTint = pow(tint.rgb, vec3(2.2));
vPart = part;
vPlace = place.xy;
vShopSize = place.zw;
vWorld = (modelMatrix * vec4(position, 1.0)).xyz;
vOutward = normal;
`

export const SHOP_FRAGMENT_DECLARATIONS = /* glsl */ `
uniform sampler2D signMap;
uniform mediump sampler2DArray interiorMap;
uniform float night;
uniform vec3 horizonColor;
uniform vec3 skyColor;
varying vec3 vTint;
flat varying vec4 vPart;
varying vec2 vPlace;
flat varying vec2 vShopSize;
varying vec3 vWorld;
flat varying vec3 vOutward;

const float REPEAT = 16.0 / 3.0;

/** A painted layer, or nothing above its top. The pictures are stored upside down. */
vec4 painted(vec2 at, float bottom, float height, float layer, vec2 band, vec2 dx, vec2 dy) {
  float up = (at.y - bottom) / height;
  float inside = step(0.0, up) * step(up, 1.0);
  vec2 scale = vec2(1.0 / REPEAT, -band.y / height);
  return textureGrad(interiorMap, vec3(at.x / REPEAT, band.x + (1.0 - up) * band.y, layer), dx * scale, dy * scale) * inside;
}
`

export const SHOP_COLOR = /* glsl */ `
int shopPart = int(vPart.x + 0.5);
vec3 shopGlow = vec3(0.0);
diffuseColor.rgb = vTint;
if (shopPart == 1) {
  diffuseColor.rgb = texture2D(signMap, vPlace).rgb;
  shopGlow = diffuseColor.rgb * night * 0.55;
} else if (shopPart == 0) {
  vec2 dx = dFdx(vPlace);
  vec2 dy = dFdy(vPlace);
  vec2 blur = abs(dx) + abs(dy) + 0.001;
  float trade = floor(vPart.y + 0.5);
  float seed = vPart.z / 255.0;
  vec3 alongWall = vec3(vOutward.z, 0.0, -vOutward.x);
  vec3 fromEye = normalize(vWorld - cameraPosition);
  vec3 ray = vec3(dot(fromEye, alongWall), fromEye.y, max(-dot(fromEye, vOutward), 0.12));
  vec2 slope = ray.xy / ray.z;
  vec2 shift = vec2(seed * REPEAT, 0.0);

  // The room behind the glass: back wall, side walls, floor and ceiling.
  float depth = 4.2;
  float toFloor = slope.y < 0.0 ? -vPlace.y / slope.y : 1e3;
  float toCeiling = slope.y > 0.0 ? (3.0 - vPlace.y) / slope.y : 1e3;
  float toSide = abs(slope.x) > 0.001 ? ((slope.x > 0.0 ? vShopSize.x : 0.0) - vPlace.x) / slope.x : 1e3;
  float reached = min(min(toFloor, toCeiling), min(toSide, depth));
  vec3 room;
  if (reached == depth || reached == toSide) {
    vec2 at = reached == depth ? vPlace + slope * depth + shift : vec2(reached, vPlace.y + slope.y * reached);
    room = painted(at, 0.0, 3.2, trade, vec2(0.0, 1.0), dx * 1.4, dy * 1.4).rgb * (reached == depth ? 1.0 : 0.72);
  } else if (reached == toFloor) {
    room = vec3(0.24, 0.2, 0.16) * (1.0 - 0.1 * reached);
  } else {
    float lamps = smoothstep(0.35, 0.3, abs(fract(reached / 1.4) - 0.5) + 0.1);
    room = mix(vec3(0.62, 0.6, 0.56), vec3(1.6, 1.5, 1.3), lamps);
  }

  vec2 standing = vPlace + slope * 2.1 + shift;
  float half_ = mod(trade, 2.0) * 0.5;
  vec4 goods = painted(standing, 0.0, 2.0, FLOOR_LAYER + floor(trade / 2.0), vec2(half_, 0.5), dx * 1.2, dy * 1.2);
  float isInRoom = step(0.0, vPlace.x + slope.x * 2.1) * step(vPlace.x + slope.x * 2.1, vShopSize.x);
  room = room * (1.0 - goods.a * isInRoom) + goods.rgb * isInRoom;
  vec4 display = painted(vPlace + slope * 0.4 + shift, 0.5, 2.0, WINDOW_LAYER + trade, vec2(0.0, 1.0), dx, dy);
  room = room * (1.0 - display.a) + display.rgb;

  // The front: a door, the panes and the base under them.
  float doorStart = seed < 0.5 ? 0.12 : vShopSize.x - 1.12;
  float inDoor = step(doorStart, vPlace.x) * step(vPlace.x, doorStart + 1.0);
  float base = mix(1.0 - smoothstep(0.42, 0.42 + blur.y, vPlace.y), 1.0 - smoothstep(0.1, 0.1 + blur.y, vPlace.y), inDoor);
  float paneWidth = (vShopSize.x - 1.1) / max(floor((vShopSize.x - 1.1) / 1.7 + 0.5), 1.0);
  float fromDoor = seed < 0.5 ? vPlace.x - 1.12 : vPlace.x;
  float post = abs(fract(fromDoor / paneWidth - 0.5) - 0.5) * paneWidth;
  post = min(post, min(abs(vPlace.x - doorStart), abs(vPlace.x - doorStart - 1.0)));
  post = min(post, min(vPlace.x, vShopSize.x - vPlace.x));
  float frameLine = 1.0 - smoothstep(0.035, 0.035 + blur.x, post);
  frameLine = max(frameLine, smoothstep(vShopSize.y - 0.09 - blur.y, vShopSize.y - 0.09, vPlace.y));
  frameLine = max(frameLine, (1.0 - smoothstep(0.02, 0.02 + blur.y, abs(vPlace.y - 2.1))) * inDoor);
  vec3 frameColor = mix(vec3(0.05), vTint, 0.35);
  float solid = max(base, frameLine);

  // Some shops close at night, and their shutters come down. Clubs only open then.
  float isClub = step(0.5, vPart.w);
  float isLate = smoothstep(0.75, 0.95, night);
  float isOpen = mix(1.0 - step(0.72, seed) * isLate, isLate, isClub);
  float slats = 0.75 + 0.25 * step(0.2, fract(vPlace.y / 0.11));
  vec3 shutter = vec3(0.2, 0.205, 0.21) * mix(slats, 0.95, smoothstep(0.03, 0.1, blur.y));

  float glass = (1.0 - solid) * isOpen;
  vec3 mirrorRay = reflect(fromEye, vOutward);
  vec3 mirror = mix(vec3(0.07, 0.066, 0.06) * (1.0 - night * 0.8), mix(horizonColor, skyColor, 0.4), smoothstep(0.2, 0.26, mirrorRay.y));
  float fresnel = 0.09 + 0.8 * pow(1.0 - ray.z, 4.0);
  diffuseColor.rgb = mix(mix(shutter, room * 0.1, isOpen), frameColor, solid);
  // Lamps are on by day too, but the street outside is much brighter then.
  vec3 party = mix(vec3(1.5, 0.25, 0.95), vec3(0.25, 0.5, 1.7), smoothstep(0.2, 0.8, fract(vPlace.x / 2.6 + seed * 7.0)));
  vec3 lamplight = mix(vec3(1.0, 0.9, 0.76), party, isClub);
  shopGlow = glass * (room * mix(0.36, 0.72, night) * lamplight * (1.0 - fresnel) + mirror * fresnel);
}
`

export const SHOP_GLOW = /* glsl */ `
totalEmissiveRadiance += shopGlow;
`
