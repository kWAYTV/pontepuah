import { type DataTexture, MeshDepthMaterial, MeshLambertMaterial, RGBADepthPacking, type Texture, type WebGLProgramParametersWithUniforms } from 'three'

const SKIN = /* glsl */ `
uniform highp sampler2D poseMap;
attribute vec4 skin;
attribute float person;
attribute vec4 dye;
varying vec4 vDye;
varying float vKind;

vec4 poseTexel(float bone, int half_) {
  return texelFetch(poseMap, ivec2(int(bone + 0.5) * 2 + half_, int(person + 0.5)), 0);
}

vec3 turned(vec4 turn, vec3 point) {
  return point + 2.0 * cross(turn.xyz, cross(turn.xyz, point) + turn.w * point);
}
`

const NORMAL = /* glsl */ `
float secondBone = skin.z / 255.0;
vec4 turnA = normalize(poseTexel(skin.x, 0));
vec4 turnB = normalize(poseTexel(skin.y, 0));
objectNormal = normalize(mix(turned(turnA, normal), turned(turnB, normal), secondBone));
`

const POSITION = /* glsl */ `
vec3 bound = position * 2.0;
transformed = mix(turned(turnA, bound) + poseTexel(skin.x, 1).xyz, turned(turnB, bound) + poseTexel(skin.y, 1).xyz, secondBone);
vDye = dye;
vKind = kind;
`

const DECLARATIONS = /* glsl */ `
uniform sampler2D peopleMap;
varying vec4 vDye;
varying float vKind;

/** Two colors of clothes, each packed in one number. */
vec3 unpackDye(float packed) {
  vec3 color = vec3(floor(packed / 65536.0), floor(mod(packed, 65536.0) / 256.0), mod(packed, 256.0)) / 255.0;
  return color * color;
}
`

const COLOR = /* glsl */ `
vec4 cloth = texture2D(peopleMap, vMapUv);
bool isHair = vKind > 0.5;
if (isHair && cloth.a < 0.5) discard;
float mark = isHair ? 0.0 : cloth.a * 2.0 - 1.0;
float shade = dot(cloth.rgb, vec3(0.2126, 0.7152, 0.0722));
vec3 body = cloth.rgb;
if (vDye.y > 0.0) body = mix(body, unpackDye(vDye.x) * shade / vDye.y, smoothstep(0.3, 0.8, mark));
if (vDye.w > 0.0) body = mix(body, unpackDye(vDye.z) * shade / vDye.w, smoothstep(-0.3, -0.8, mark));
diffuseColor.rgb = body;
`

export function createFigureMaterial(picture: Texture, poses: DataTexture): MeshLambertMaterial {
  const material = new MeshLambertMaterial({ map: picture })
  material.onBeforeCompile = (shader) => {
    pose(shader, poses)
    shader.uniforms.peopleMap = { value: picture }
    shader.vertexShader = shader.vertexShader.replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>\n${NORMAL}`)
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>\n${DECLARATIONS}`)
      .replace('#include <map_fragment>', COLOR)
  }
  return material
}

/** Shadows have to move like the body that casts them. */
export function createFigureShadow(poses: DataTexture): MeshDepthMaterial {
  const material = new MeshDepthMaterial({ depthPacking: RGBADepthPacking })
  material.onBeforeCompile = (shader) => {
    pose(shader, poses)
    shader.vertexShader = shader.vertexShader.replace(POSITION, `vec3 objectNormal;\n${NORMAL}\n${POSITION}`)
  }
  return material
}

function pose(shader: WebGLProgramParametersWithUniforms, poses: DataTexture) {
  shader.uniforms.poseMap = { value: poses }
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', `#include <common>\nattribute float kind;\n${SKIN}`)
    .replace('#include <begin_vertex>', `#include <begin_vertex>\n${POSITION}`)
}
