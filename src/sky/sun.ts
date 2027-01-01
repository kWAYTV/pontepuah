import { Color, DirectionalLight, Fog, HemisphereLight, type Scene, Vector3 } from 'three'
import type { Daylight } from './daylight.ts'

interface Hour {
  at: number
  sun: number
  sunColor: number
  ambient: number
  horizon: number
  sky: number
  night: number
}

const HOURS: Hour[] = [
  { at: 0, sun: 0.8, sunColor: 0x8fa6d8, ambient: 1.5, horizon: 0x121a2b, sky: 0x070b16, night: 1 },
  { at: 6, sun: 0.8, sunColor: 0x8fa6d8, ambient: 1.5, horizon: 0x1c2740, sky: 0x0b1122, night: 1 },
  { at: 7.5, sun: 1.5, sunColor: 0xffb47a, ambient: 1.8, horizon: 0xe0ab87, sky: 0x54759f, night: 0.35 },
  { at: 9.5, sun: 3.4, sunColor: 0xffeccf, ambient: 2.6, horizon: 0xb9cfde, sky: 0x4f86bd, night: 0 },
  { at: 17.5, sun: 3.5, sunColor: 0xffeccf, ambient: 2.6, horizon: 0xbccfda, sky: 0x4a80b8, night: 0 },
  { at: 20, sun: 2, sunColor: 0xff9c5a, ambient: 1.8, horizon: 0xe9a678, sky: 0x4a6796, night: 0.25 },
  { at: 21.5, sun: 0.8, sunColor: 0x8fa6d8, ambient: 1.6, horizon: 0x28304b, sky: 0x0e1428, night: 1 },
  { at: 24, sun: 0.8, sunColor: 0x8fa6d8, ambient: 1.5, horizon: 0x121a2b, sky: 0x070b16, night: 1 },
]

const OVERCAST = new Color(0x8b959c)
const GAME_HOURS_PER_SECOND = 1 / 75
const SHADOW_REACH = 95
const SUN_DISTANCE = 260
const colorA = new Color()
const colorB = new Color()

export class Sun {
  hour = 17
  private readonly light = new DirectionalLight()
  private readonly ambient = new HemisphereLight(0xffffff, 0xa89c86)
  private readonly fog: Fog
  private readonly direction = new Vector3()
  private readonly daylight: Daylight

  constructor(scene: Scene, daylight: Daylight, shadowPixels: number, viewDistance: number) {
    this.daylight = daylight
    this.fog = new Fog(0xffffff, viewDistance * 0.3, viewDistance)
    scene.fog = this.fog
    const { shadow } = this.light
    this.light.castShadow = shadowPixels > 0
    shadow.mapSize.setScalar(shadowPixels || 1)
    Object.assign(shadow.camera, {
      left: -SHADOW_REACH,
      right: SHADOW_REACH,
      top: SHADOW_REACH,
      bottom: -SHADOW_REACH,
      near: 10,
      far: SUN_DISTANCE * 2,
    })
    shadow.bias = -0.0006
    shadow.normalBias = 0.35
    scene.add(this.light, this.light.target, this.ambient)
  }

  update(seconds: number, x: number, y: number, z: number) {
    this.hour = (this.hour + seconds * GAME_HOURS_PER_SECOND) % 24
    this.applyHour()
    this.follow(x, y, z)
  }

  private applyHour() {
    const next = HOURS.findIndex(({ at }) => at > this.hour)
    const [from, to] = [HOURS[next - 1], HOURS[next]]
    const t = (this.hour - from.at) / (to.at - from.at)
    const blend = (a: number, b: number) => a + (b - a) * t
    const blendColor = (a: number, b: number) => colorA.set(a).lerp(colorB.set(b), t)
    const rain = this.daylight.wetness.value

    this.light.intensity = blend(from.sun, to.sun) * (1 - rain * 0.75)
    this.light.color.copy(blendColor(from.sunColor, to.sunColor))
    this.ambient.intensity = blend(from.ambient, to.ambient) * (1 + rain * 0.15)
    this.daylight.night.value = blend(from.night, to.night)
    const cloudLight = 1 - this.daylight.night.value * 0.85
    const cloud = colorB.copy(OVERCAST).multiplyScalar(cloudLight).clone()
    this.daylight.horizonColor.value.copy(blendColor(from.horizon, to.horizon)).lerp(cloud, rain * 0.85)
    this.daylight.skyColor.value.copy(blendColor(from.sky, to.sky)).lerp(cloud, rain * 0.8)
    this.fog.color.copy(this.daylight.horizonColor.value)
    this.ambient.color.copy(this.daylight.skyColor.value).lerp(colorA.set(0xffffff), 0.65)
  }

  /** Moves in whole shadow pixels, so shadow edges don't shimmer. */
  private follow(x: number, y: number, z: number) {
    const angle = ((this.hour - 6.5) / 14.5) * Math.PI
    const isDay = angle > 0.12 && angle < Math.PI - 0.12
    if (isDay) this.direction.set(Math.cos(angle), Math.max(Math.sin(angle) * 0.95, 0.24), 0.45).normalize()
    else this.direction.set(0.4, 0.8, 0.35).normalize()
    const pixel = (SHADOW_REACH * 2) / this.light.shadow.mapSize.x
    const snap = (value: number) => Math.round(value / pixel) * pixel
    this.light.target.position.set(snap(x), snap(y), snap(z))
    this.light.position.copy(this.light.target.position).addScaledVector(this.direction, SUN_DISTANCE)
  }
}
