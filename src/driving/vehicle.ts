import { VEHICLES, type VehicleKind, type VehicleSpec } from './vehicle-catalog.ts'

const KILOS_PER_CUBIC_METRE = 130
/** A scooter and its rider. */
const LIGHTEST = 95

/** A vehicle and how it is moving right now. */
export class Vehicle {
  readonly kind: VehicleKind
  readonly spec: VehicleSpec
  readonly color: number
  x: number
  y = 0
  z: number
  heading: number
  velocityX = 0
  velocityZ = 0
  fallSpeed = 0
  /** Radians. */
  steering = 0
  pitch = 0
  roll = 0
  wheelTurn = 0

  constructor(kind: VehicleKind, color: number, x: number, z: number, heading: number) {
    this.kind = kind
    this.spec = VEHICLES[kind]
    this.color = color
    this.x = x
    this.z = z
    this.heading = heading
  }

  /** Metres per second, negative in reverse. */
  get forwardSpeed(): number {
    return this.velocityX * Math.cos(this.heading) + this.velocityZ * Math.sin(this.heading)
  }

  get radius(): number {
    return this.spec.width / 2
  }

  /** People who are hit push back. */
  takeRecoil(recoil: { recoilX: number; recoilZ: number } | undefined) {
    if (!recoil) return
    const { length, width, height } = this.spec
    const kilos = Math.max(length * width * height * KILOS_PER_CUBIC_METRE, LIGHTEST)
    this.velocityX += recoil.recoilX / kilos
    this.velocityZ += recoil.recoilZ / kilos
  }

  stop() {
    this.velocityX = this.velocityZ = this.fallSpeed = 0
  }
}
