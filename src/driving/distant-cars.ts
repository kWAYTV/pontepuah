import { Color, DynamicDrawUsage, InstancedMesh, MeshLambertMaterial } from 'three'
import { placeInstance } from '../geometry/instances.ts'
import { distantCarGeometry } from './distant-car.ts'
import type { VehiclePose } from './fleet.ts'

const color = new Color()

/** Draws many cars that are too far away to see more than their shape and paint. */
export class DistantCars extends InstancedMesh {
  private readonly capacity: number

  constructor(capacity: number) {
    super(distantCarGeometry(), new MeshLambertMaterial({ vertexColors: true }), capacity)
    this.capacity = capacity
    this.instanceMatrix.setUsage(DynamicDrawUsage)
    this.setColorAt(0, color)
    this.frustumCulled = false
    this.castShadow = true
    this.count = 0
  }

  show(poses: VehiclePose[]) {
    this.count = Math.min(poses.length, this.capacity)
    for (let i = 0; i < this.count; i++) {
      const { x, y, z, heading } = poses[i]
      placeInstance(this, i, x, y, z, heading)
      this.setColorAt(i, color.set(poses[i].color))
    }
    this.instanceMatrix.needsUpdate = true
    this.instanceColor!.needsUpdate = true
  }
}
