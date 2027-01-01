import { BufferAttribute, BufferGeometry, LineSegments, ShaderMaterial, Vector3 } from 'three'
import type { Daylight } from './daylight.ts'

const BOX = 26
const SECONDS_TO_CLEAR = 6

const VERTEX = /* glsl */ `
uniform float time;
uniform vec3 around;
attribute float tail;
void main() {
  vec3 drop = position;
  drop.y -= time * 19.0;
  drop = mod(drop - around, BOX) - BOX * 0.5 + around;
  drop.y += tail * 0.5;
  gl_Position = projectionMatrix * viewMatrix * vec4(drop, 1.0);
}
`

const FRAGMENT = /* glsl */ `
uniform float wetness;
uniform float night;
void main() {
  gl_FragColor = vec4(vec3(0.75, 0.8, 0.85) * (1.0 - night * 0.5), 0.26 * wetness);
}
`

/** Pontevedra without rain would not be Pontevedra. */
export class Rain extends LineSegments<BufferGeometry, ShaderMaterial> {
  isRaining = false
  private readonly daylight: Daylight

  constructor(daylight: Daylight, drops: number) {
    super(
      rainGeometry(drops),
      new ShaderMaterial({
        vertexShader: `#define BOX ${BOX.toFixed(1)}\n${VERTEX}`,
        fragmentShader: FRAGMENT,
        transparent: true,
        depthWrite: false,
        uniforms: {
          time: { value: 0 },
          around: { value: new Vector3() },
          wetness: daylight.wetness,
          night: daylight.night,
        },
      }),
    )
    this.daylight = daylight
    this.frustumCulled = false
  }

  update(seconds: number, cameraPosition: Vector3) {
    const { wetness } = this.daylight
    const change = seconds / SECONDS_TO_CLEAR
    wetness.value = Math.min(Math.max(wetness.value + (this.isRaining ? change : -change), 0), 1)
    this.visible = wetness.value > 0.02
    this.material.uniforms.time.value += seconds
    this.material.uniforms.around.value.copy(cameraPosition)
  }
}

function rainGeometry(drops: number): BufferGeometry {
  const positions = new Float32Array(drops * 6)
  const tails = new Float32Array(drops * 2)
  for (let i = 0; i < drops; i++) {
    const drop = [Math.random() * BOX, Math.random() * BOX, Math.random() * BOX]
    positions.set([...drop, ...drop], i * 6)
    tails[i * 2 + 1] = 1
  }
  const geometry = new BufferGeometry()
  geometry.setAttribute('position', new BufferAttribute(positions, 3))
  geometry.setAttribute('tail', new BufferAttribute(tails, 1))
  return geometry
}
