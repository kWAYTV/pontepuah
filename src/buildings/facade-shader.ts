export const FACADE_VERTEX_DECLARATIONS = /* glsl */ `
attribute vec4 tint;
attribute vec4 frame;
attribute vec4 facade;
attribute vec4 bay;
varying vec3 vTint;
flat varying vec4 vFrame;
flat varying vec4 vFacade;
varying vec2 vBay;
flat varying vec2 vBaySize;
varying vec3 vWorld;
flat varying vec3 vOutward;
`

export const FACADE_VERTEX = /* glsl */ `
vTint = tint.rgb;
vFrame = vec4(pow(frame.rgb / 255.0, vec3(2.2)), frame.a);
vFacade = facade;
vBay = bay.xy;
vBaySize = bay.zw;
vWorld = (modelMatrix * vec4(position, 1.0)).xyz;
vOutward = normal;
`

export const FACADE_FRAGMENT_DECLARATIONS = /* glsl */ `
uniform sampler2D noiseMap;
uniform float night;
uniform vec3 horizonColor;
uniform vec3 skyColor;
varying vec3 vTint;
flat varying vec4 vFrame;
flat varying vec4 vFacade;
varying vec2 vBay;
flat varying vec2 vBaySize;
varying vec3 vWorld;
flat varying vec3 vOutward;

float chance(vec2 seed) {
  return fract(sin(dot(seed, vec2(12.9898, 78.233))) * 43758.5453);
}

/** 1 inside a box and 0 outside, blurred as it gets smaller on screen. All in metres. */
float box(vec2 point, vec2 middle, vec2 halfSize, vec2 blur) {
  vec2 inside = 1.0 - smoothstep(halfSize - blur * 0.5, halfSize + blur * 0.5, abs(point - middle));
  return inside.x * inside.y;
}

/** A round-headed opening that starts at the floor. */
float arch(vec2 point, float middle, float halfWidth, float top, vec2 blur) {
  float spring = top - halfWidth;
  float round = length(vec2(point.x - middle, max(point.y - spring, 0.0)));
  return 1.0 - smoothstep(halfWidth - blur.x * 0.5, halfWidth + blur.x * 0.5, round);
}

float lines(float position, float spacing, float width, float blur) {
  float edge = abs(fract(position / spacing - 0.5) - 0.5) * spacing;
  return (1.0 - smoothstep(width, width + blur + 0.002, edge)) * (1.0 - smoothstep(spacing * 0.25, spacing, blur));
}

/** Blocks laid in rows, each row shifted by half a block. x is the joints, y varies from block to block. */
vec2 blocks(vec2 wall, vec2 size, float joint, vec2 blur) {
  float row = floor(wall.y / size.y);
  float shift = mod(row, 2.0) * 0.5 * size.x;
  float gaps = max(lines(wall.x + shift, size.x, joint, blur.x), lines(wall.y, size.y, joint, blur.y));
  return vec2(gaps, chance(vec2(floor((wall.x + shift) / size.x), row)));
}

/** An empty shop behind its window: the back wall, the floor and a ceiling, lit from the street. Takes a place on the glass, in metres. */
vec3 emptyShop(vec2 at, vec3 ray, float ceiling, float seed) {
  const float DEPTH = 5.0;
  vec2 slope = ray.xy / ray.z;
  float toFloor = slope.y < 0.0 ? -at.y / slope.y : 1e3;
  float toCeiling = slope.y > 0.0 ? max(ceiling - at.y, 0.0) / slope.y : 1e3;
  float reached = min(min(toFloor, toCeiling), DEPTH);
  vec3 walls = mix(vec3(0.3, 0.28, 0.25), vec3(0.2, 0.22, 0.22), seed);
  vec3 color = reached == toFloor ? vec3(0.16, 0.135, 0.11) : reached == toCeiling ? vec3(0.22) : walls;
  float across = at.x + slope.x * reached;
  if (reached == DEPTH) color *= 0.8 + 0.2 * step(0.5, fract(across / 3.4 + seed));
  return color * mix(1.5, 0.45, reached / DEPTH);
}

/** What a window mirrors: the sky above and the buildings across the street below. */
vec3 mirrored(vec3 direction) {
  vec3 sky = mix(horizonColor, skyColor, smoothstep(0.05, 0.7, direction.y));
  float skyline = 0.16 + 0.12 * chance(floor(direction.xz * 9.0));
  return mix(vec3(0.075, 0.07, 0.064) * (1.0 - night * 0.8), sky, smoothstep(skyline - 0.02, skyline + 0.02, direction.y));
}
`

/** Materials: 0 plaster, 1 roof tiles, 2 flat roof, 3 granite, 4 brick, 5 tile, 6 panels, 7 glass, 8 metal. */
export const FACADE_COLOR = /* glsl */ `
int wallKind = int(vFacade.x + 0.5);
int floorKind = int(vFacade.z + 0.5);
float seed = vFacade.y;
float floorNumber = vFrame.w;
vec3 facadeColor = pow(vTint, vec3(2.2));
vec3 alongWall = vec3(vOutward.z, 0.0, -vOutward.x);
vec2 wall = vec2(dot(vWorld, alongWall), vWorld.y);
vec2 wallBlur = fwidth(wall) + 0.0005;
float windowLight = 0.0;
vec3 roomLight = vec3(0.0);
vec3 glassMirror = vec3(0.0);

if (wallKind == 1) {
  float blur = fwidth(vBay.x);
  float near = 1.0 - smoothstep(0.05, 0.22, blur);
  float ridges = 0.5 + 0.5 * sin(vBay.x * 25.0);
  float rows = smoothstep(0.0, 0.25, fract(vBay.y * 1.1));
  float grain = texture2D(noiseMap, vWorld.xz / 7.0).r;
  facadeColor *= mix(0.86, (0.62 + ridges * 0.42) * (0.8 + rows * 0.2), near) * (0.72 + grain * 0.5);
} else if (wallKind == 2) {
  facadeColor *= 0.7 + texture2D(noiseMap, vWorld.xz / 9.0).g * 0.5;
} else {
  vec3 stains = texture2D(noiseMap, vec2(wall.x / 9.0, wall.y / 23.0)).rgb;
  vec3 grain = texture2D(noiseMap, wall / 1.7).rgb;
  facadeColor *= 0.84 + stains.r * 0.18 + grain.b * 0.1;
  if (wallKind == 3) {
    vec2 stone = blocks(wall, vec2(0.92, 0.41), 0.007, wallBlur);
    facadeColor *= 0.86 + stone.y * 0.2 + grain.g * 0.12;
    facadeColor *= 1.0 - stone.x * 0.34;
  } else if (wallKind == 4) {
    vec2 brick = blocks(wall, vec2(0.25, 0.066), 0.005, wallBlur);
    facadeColor *= 0.84 + brick.y * 0.26;
    facadeColor = mix(facadeColor, vec3(0.42, 0.4, 0.37), brick.x * 0.6);
  } else if (wallKind == 5) {
    vec2 tiles = blocks(wall, vec2(0.2, 0.1), 0.004, wallBlur);
    facadeColor *= (0.9 + tiles.y * 0.16) * (1.0 - tiles.x * 0.25);
  } else if (wallKind == 6) {
    vec2 panel = blocks(wall, vec2(1.2, 0.75), 0.006, wallBlur);
    facadeColor *= (0.94 + panel.y * 0.08) * (1.0 - panel.x * 0.4);
  } else if (wallKind == 8) {
    facadeColor *= 0.86 + 0.14 * sin(wall.x * 24.0) * (1.0 - smoothstep(0.03, 0.12, wallBlur.x));
  }
  // Damp climbs from the ground and runs down from the sills, as on every wall in Galicia.
  if (floorNumber < 0.5) facadeColor *= 1.0 - 0.22 * (1.0 - smoothstep(0.0, 0.7, vBay.y * vBaySize.y + stains.g * 0.4));
}

if (floorKind > 0 && wallKind != 1 && wallKind != 2) {
  vec2 size = vBaySize;
  vec2 id = vec2(floor(vBay.x), floorNumber);
  vec2 cell = vec2(fract(vBay.x) * size.x, vBay.y * size.y);
  vec2 blur = vec2(fwidth(vBay.x) * size.x, fwidth(vBay.y) * size.y) + 0.001;
  float luck = chance(id + seed);
  float half_ = size.x * 0.5;

  // Defaults: a window with a sill at 0.95 m. Everything below is in metres.
  vec2 middle = vec2(half_, 0.95 + (size.y - 1.4) * 0.5);
  vec2 halfSize = vec2(min(half_ * 0.62, 0.62), (size.y - 1.4) * 0.5);
  vec2 panes = vec2(halfSize.x, 9.0);
  float depth = 0.2;
  float bar = 0.03;
  vec3 frameColor = vFrame.rgb;
  bool isArch = false;
  bool isShut = false;
  // Ground floors without a known shop: each pair of bays is a shop to let, a shut one or the way in to the flats.
  bool isPremises = (floorKind == 9 || floorKind == 12) && floorNumber < 0.5;
  float unit = chance(vec2(floor(id.x * 0.5), seed + 5.0));
  bool isHallway = isPremises && chance(vec2(id.x, seed + 9.0)) < 0.16;
  bool isShutter = floorKind == 11 || (isPremises && !isHallway && unit < 0.45);

  if (isPremises) {
    float top = min(size.y - 0.5, 2.9);
    halfSize = isHallway ? vec2(min(half_ * 0.7, 0.85), min(top, 2.5) * 0.5) : vec2(half_ - 0.16, top * 0.5);
    middle.y = halfSize.y;
    if (!isHallway && !isShutter) { halfSize.y -= 0.2; middle.y += 0.2; }
    panes = vec2(isHallway ? 0.8 : max(halfSize.x, 0.9), 9.0);
    isShut = isShutter;
    depth = isHallway ? 0.35 : 0.14;
    bar = 0.035;
  } else if (floorKind == 2 || floorKind == 3 || floorKind == 4) {
    halfSize = vec2(min(half_ * 0.6, 0.6), (size.y - 0.55) * 0.5);
    middle.y = halfSize.y + 0.04;
    panes.y = 0.62;
  } else if (floorKind == 5) {
    halfSize = vec2(half_ * 0.86, (size.y - 0.5) * 0.5);
    middle.y = halfSize.y + 0.04;
    panes.x = 0.95;
    depth = 0.45;
  } else if (floorKind == 6) {
    halfSize = vec2(half_ + 1.0, (size.y - 0.75) * 0.5);
    middle.y = 0.6 + halfSize.y;
    panes = vec2(0.42, 0.46);
    depth = 0.03;
    bar = 0.026;
  } else if (floorKind == 8) {
    halfSize.x = half_ + 1.0;
    panes.x = 1.2;
  } else if (floorKind == 9) {
    halfSize = vec2(half_ + 1.0, size.y * 0.5 - 0.06);
    middle.y = size.y * 0.5;
    panes = vec2(1.3, size.y * 0.5);
    depth = 0.02;
  } else if (floorKind == 10 || floorKind == 14 || floorKind == 12) {
    bool isDoor = luck < 0.36;
    halfSize = isDoor ? vec2(min(half_ * 0.6, 0.6), min(size.y * 0.41, 1.25)) : vec2(min(half_ * 0.6, 0.6), min(size.y * 0.24, 0.7));
    middle.y = isDoor ? halfSize.y : 1.05 + halfSize.y;
    isShut = isDoor;
    if (floorKind == 14) { depth = 1.6; halfSize = vec2(half_ - 0.12, size.y * 0.41); middle.y = halfSize.y; isShut = false; }
  } else if (floorKind == 11) {
    halfSize = vec2(min(half_ * 0.88, 1.7), min(size.y * 0.42, 1.35));
    middle.y = halfSize.y;
    isShut = true;
    depth = 0.12;
  } else if (floorKind == 13) {
    isArch = true;
    halfSize = vec2(half_ - 0.22, size.y * 0.44);
    middle.y = halfSize.y;
    depth = 1.6;
  }

  // Looking into the wall: the ray from the eye goes on to the glass, which is set back from the wall.
  vec3 fromEye = normalize(vWorld - cameraPosition);
  vec3 ray = vec3(dot(fromEye, alongWall), fromEye.y, max(-dot(fromEye, vOutward), 0.08));
  float detail = 1.0 - smoothstep(0.08, 0.35, blur.y);
  vec2 onGlass = cell + ray.xy / ray.z * depth * detail;

  float opening = isArch ? arch(cell, half_, halfSize.x, halfSize.y * 2.0, blur) : box(cell, middle, halfSize, blur);
  float seen = isArch ? arch(onGlass, half_, halfSize.x, halfSize.y * 2.0, blur) : box(onGlass, middle, halfSize, blur);

  // Stone or plaster around the opening.
  if (floorKind <= 4 || floorKind == 10 || floorKind == 13 || isHallway) {
    float surround = isArch ? arch(cell, half_, halfSize.x + 0.2, halfSize.y * 2.0 + 0.2, blur) : box(cell, middle, halfSize + 0.13, blur);
    facadeColor *= 1.0 + (wallKind == 3 ? 0.14 : 0.1) * surround;
    float sill = box(cell, vec2(middle.x, middle.y - halfSize.y - 0.05), vec2(halfSize.x + 0.18, 0.05), blur);
    facadeColor *= 1.0 + 0.22 * sill * step(0.4, middle.y - halfSize.y);
    facadeColor *= 1.0 - 0.25 * box(cell, vec2(middle.x, middle.y - halfSize.y - 0.17), vec2(halfSize.x + 0.16, 0.07), blur) * step(0.4, middle.y - halfSize.y);
  }

  vec3 reveal = facadeColor * (cell.y > middle.y + halfSize.y * 0.6 ? 0.34 : 0.55);
  vec2 fromCorner = onGlass - (middle - halfSize);
  float frameLine = 1.0 - box(onGlass, middle, halfSize - bar * 1.7, blur);
  frameLine = max(frameLine, lines(fromCorner.x, panes.x, bar * 0.6, blur.x));
  frameLine = max(frameLine, lines(fromCorner.y, panes.y, bar * 0.6, blur.y));

  vec3 mirrorRay = reflect(fromEye, vOutward);
  float fresnel = 0.1 + 0.9 * pow(1.0 - ray.z, 4.0);
  vec3 pane = vec3(0.026, 0.028, 0.03);
  float isGlass = 1.0;

  if (isShut) {
    float slats = isShutter ? lines(onGlass.y, 0.11, 0.012, blur.y) : lines(onGlass.x, 0.17, 0.008, blur.x);
    vec3 paint = isShutter ? mix(vec3(0.34, 0.35, 0.35), vFrame.rgb, 0.3) * (0.7 + 0.5 * fract(unit * 17.0)) : mix(vec3(0.09, 0.045, 0.025), vec3(0.03, 0.055, 0.04), step(0.6, chance(vec2(seed, 3.0))));
    pane = paint * (1.0 - slats * 0.4);
    frameColor = paint * 0.8;
    isGlass = 0.0;
  } else if (floorKind == 13 || floorKind == 14) {
    // Under the arcade: the shaded shopfronts at the back.
    float back = lines(onGlass.x, 1.6, 0.06, blur.x);
    pane = mix(vec3(0.03, 0.03, 0.032), facadeColor * 0.3, max(back, step(2.3, onGlass.y)));
    pane += vec3(0.5, 0.34, 0.16) * step(onGlass.y, 2.2) * (1.0 - back) * (0.05 + 0.5 * night) * step(0.3, chance(vec2(floor(onGlass.x / 1.6), id.x + seed)));
    frameLine = 0.0;
    isGlass = 0.0;
  } else if (isPremises) {
    vec3 room = emptyShop(vec2(cell.x + id.x * size.x, onGlass.y), ray, size.y - 0.3, fract(unit * 31.0));
    // Some windows are papered over while the place is empty.
    bool isPapered = !isHallway && unit > 0.86 && onGlass.y < 2.1;
    vec3 paper = vec3(0.44, 0.41, 0.34) * (0.85 + 0.15 * chance(floor(onGlass * vec2(1.7, 1.3)) + id));
    pane = isPapered ? paper : room * (isHallway ? vec3(1.5, 1.35, 1.1) : vec3(1.0));
    isGlass = isPapered ? 0.5 : 1.0;
    windowLight = isHallway ? night * 0.8 : 0.0;
    roomLight = vec3(1.0, 0.78, 0.5) * (0.3 + room);
  } else {
    // Curtains hang just behind the glass, and blinds just in front of the room.
    vec2 inRoom = cell + ray.xy / ray.z * (depth + 0.16) * detail;
    float curtain = step(0.55, chance(id * 2.3 + seed)) * step(halfSize.x * (0.45 + 0.4 * luck), abs(inRoom.x - middle.x));
    float folds = 0.75 + 0.25 * sin(inRoom.x * 55.0) * detail;
    pane = mix(pane, vec3(0.42, 0.4, 0.36) * folds, curtain * (floorKind == 6 ? 0.5 : 0.85));
    float blind = step(chance(id * 3.1 + seed), 0.5) * (0.15 + 0.7 * chance(id * 1.7 + seed));
    float isBlind = floorKind == 6 || floorKind >= 8 || wallKind == 3 ? 0.0 : step(middle.y + halfSize.y - blind * halfSize.y * 2.0, onGlass.y);
    pane = mix(pane, vec3(0.5, 0.49, 0.46) * (1.0 - lines(onGlass.y, 0.05, 0.006, blur.y) * 0.3), isBlind);
    isGlass = 1.0 - isBlind;
    windowLight = step(0.64, luck) * night * (1.0 - isBlind * 0.9);
    roomLight = mix(vec3(1.0, 0.52, 0.2), vec3(1.0, 0.74, 0.46), chance(id * 2.3 + seed)) * (0.4 + 0.6 * smoothstep(0.0, 2.2, inRoom.y)) * (1.0 - curtain * 0.35);
  }

  float glass = opening * seen * (1.0 - frameLine);
  vec3 inside = mix(frameColor * (0.82 + 0.18 * detail), pane, 1.0 - frameLine);
  facadeColor = mix(facadeColor, mix(reveal, inside, seen), opening);
  windowLight *= glass;
  glassMirror = mirrored(mirrorRay) * fresnel * glass * isGlass;

  // Shade under balconies, galleries and eaves.
  if (floorKind != 6 && (floorKind != 9 || isPremises)) facadeColor *= 1.0 - 0.3 * smoothstep(size.y - 0.5, size.y, cell.y) * step(0.5, floorNumber);
}
diffuseColor.rgb = facadeColor;
`

export const FACADE_GLOW = /* glsl */ `
totalEmissiveRadiance += windowLight * roomLight * 0.62 + glassMirror * 0.8;
`
