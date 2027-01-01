import { Color, DynamicDrawUsage, Euler, Group, InstancedMesh, type Material, Matrix4, Mesh, Quaternion, Vector3 } from 'three'
import { PATROL_KINDS } from '../../city-format/city.ts'
import type { ModelLibrary } from '../models/model-library.ts'
import { VehicleShape } from '../falls/vehicle-shape.ts'
import { DistantCars } from './distant-cars.ts'
import { Indicators, type Lamp, lampsOf } from './indicators.ts'
import { VEHICLE_KINDS, VEHICLES, type VehicleKind, type VehicleSpec } from './vehicle-catalog.ts'
import type { Daylight } from '../sky/daylight.ts'
import { vehicleMaterials } from './vehicle-material.ts'
import type { Vehicle } from './vehicle.ts'
import type { Turn } from '../streets/journey.ts'

/** From here on cars are only a shape with their paint. Other vehicles don't look like cars from afar either. */
const DETAILED_WITHIN = 55
const LIKE_CARS = new Set<VehicleKind>(['car', 'taxi', 'hatch-small', 'suv', 'estate', ...PATROL_KINDS])

const body = new Matrix4()
const wheel = new Matrix4()
const position = new Vector3()
const rotation = new Quaternion()
const euler = new Euler()
const scale = new Vector3(1, 1, 1)
const color = new Color()

export type VehiclePose = Pick<
  Vehicle,
  'x' | 'y' | 'z' | 'heading' | 'pitch' | 'roll' | 'steering' | 'wheelTurn' | 'color' | 'kind'
> & { signal?: Turn }

/** Draws all the vehicles of each kind at once, and the ones far from the player with less detail. */
export class Fleet extends Group {
  private readonly models: Record<VehicleKind, VehicleInstances>
  private readonly distant: DistantCars
  private readonly indicators: Indicators

  static async load(models: ModelLibrary, daylight: Daylight, countPerKind: number): Promise<Fleet> {
    const materials = vehicleMaterials(daylight)
    const entries = await Promise.all(
      VEHICLE_KINDS.map(async (kind) => [kind, new VehicleInstances(await models.load(kind), VEHICLES[kind], countPerKind, materials)]),
    )
    return new Fleet(Object.fromEntries(entries), countPerKind)
  }

  private constructor(models: Record<VehicleKind, VehicleInstances>, most: number) {
    super()
    this.models = models
    this.distant = new DistantCars(most)
    this.indicators = new Indicators(Object.fromEntries(VEHICLE_KINDS.map((kind) => [kind, lampsOf(models[kind].bodies)])) as Record<VehicleKind, Lamp[]>, most)
    this.add(...Object.values(models), this.distant, this.indicators)
  }

  /** What someone who falls on a vehicle of this kind lands on. */
  shapeOf(kind: VehicleKind): VehicleShape {
    const { wheels, wheelRadius } = VEHICLES[kind]
    return new VehicleShape(this.models[kind].bodies.map(({ geometry }) => geometry), wheels, wheelRadius)
  }

  draw(vehicles: Iterable<VehiclePose>, x: number, z: number) {
    const distant: VehiclePose[] = []
    for (const model of Object.values(this.models)) model.begin()
    this.indicators.begin()
    for (const vehicle of vehicles) {
      const isFar = Math.hypot(vehicle.x - x, vehicle.z - z) > DETAILED_WITHIN
      if (isFar && LIKE_CARS.has(vehicle.kind)) distant.push(vehicle)
      else {
        this.models[vehicle.kind].draw(vehicle)
        this.indicators.draw(vehicle)
      }
    }
    for (const model of Object.values(this.models)) model.end()
    this.indicators.end()
    this.distant.show(distant)
  }
}

class VehicleInstances extends Group {
  readonly bodies: InstancedMesh[] = []
  private readonly wheels: InstancedMesh[] = []
  private readonly spec: VehicleSpec
  private readonly capacity: number
  private drawn = 0

  constructor(model: Group, spec: VehicleSpec, capacity: number, materials: Map<string, Material>) {
    super()
    this.spec = spec
    this.capacity = capacity
    model.traverse((object) => {
      if (!(object instanceof Mesh)) return
      const isWheel = object.name === 'wheel'
      const mesh = new InstancedMesh(object.geometry, materials.get(object.name) ?? object.material, capacity * (isWheel ? spec.wheels.length : 1))
      mesh.name = object.name
      mesh.instanceMatrix.setUsage(DynamicDrawUsage)
      mesh.castShadow = true
      mesh.frustumCulled = false
      if (mesh.name === 'paint') for (let i = 0; i < capacity; i++) mesh.setColorAt(i, color.set(0xffffff))
      ;(isWheel ? this.wheels : this.bodies).push(mesh)
      this.add(mesh)
    })
  }

  begin() {
    this.drawn = 0
  }

  draw(vehicle: VehiclePose) {
    if (this.drawn === this.capacity) return
    const i = this.drawn++
    position.set(vehicle.x, vehicle.y, vehicle.z)
    rotation.setFromEuler(euler.set(vehicle.roll, -vehicle.heading, vehicle.pitch, 'YZX'))
    body.compose(position, rotation, scale)
    for (const mesh of this.bodies) {
      mesh.setMatrixAt(i, body)
      if (mesh.name === 'paint') mesh.setColorAt(i, color.set(vehicle.color))
    }
    this.spec.wheels.forEach(([x, y, z], k) => {
      const steering = x > 0 ? -vehicle.steering : 0
      rotation.setFromEuler(euler.set(0, steering, -vehicle.wheelTurn, 'YZX'))
      wheel.compose(position.set(x, y, z), rotation, scale).premultiply(body)
      for (const mesh of this.wheels) mesh.setMatrixAt(i * this.spec.wheels.length + k, wheel)
    })
  }

  end() {
    for (const mesh of this.bodies) mesh.count = this.drawn
    for (const mesh of this.wheels) mesh.count = this.drawn * this.spec.wheels.length
    for (const mesh of [...this.bodies, ...this.wheels]) {
      mesh.instanceMatrix.needsUpdate = true
      if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true
    }
  }
}
