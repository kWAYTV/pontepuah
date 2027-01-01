import { Group, SpotLight } from 'three'
import type { Daylight } from '../sky/daylight.ts'
import type { Vehicle } from './vehicle.ts'

const BRIGHTNESS = 260
const REACH = 55

/** The beam of the vehicle the player drives. It is always in the scene, because adding lights rebuilds every shader. */
export class Headlights extends Group {
  private readonly light = new SpotLight(0xfff0d2, 0, REACH, 0.55, 0.7, 1.6)
  private readonly daylight: Daylight

  constructor(daylight: Daylight) {
    super()
    this.daylight = daylight
    this.add(this.light, this.light.target)
  }

  update(vehicle: Vehicle | undefined) {
    this.light.intensity = vehicle ? this.daylight.night.value * BRIGHTNESS : 0
    if (!vehicle) return
    const { x, y, z, heading, spec } = vehicle
    const [dx, dz] = [Math.cos(heading), Math.sin(heading)]
    const front = spec.length / 2
    this.light.position.set(x + dx * front, y + 0.9, z + dz * front)
    this.light.target.position.set(x + dx * (front + 14), y - 0.2, z + dz * (front + 14))
  }
}
