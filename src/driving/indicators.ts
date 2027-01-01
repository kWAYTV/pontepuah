import { BoxGeometry, DynamicDrawUsage, InstancedMesh, type Mesh, MeshBasicMaterial } from 'three'
import { placeInstance } from '../geometry/instances.ts'
import type { VehiclePose } from './fleet.ts'
import type { VehicleKind } from './vehicle-catalog.ts'

const AMBER = 0xff8c1a
const SIZE = { along: 0.06, up: 0.09, aside: 0.14 }
/** How close to the outermost point of a lamp its outer end is. */
const OUTER_END = 0.05
/** Buses and trucks have more lights above this height. */
const HIGHEST = 1.4
const STANDS_OUT = 0.03
const BLINKS_PER_SECOND = 1.5

/** Where a vehicle has an indicator on its right side, from its middle. */
export interface Lamp {
  along: number
  up: number
  aside: number
}

/** Indicators go on the outer end of the lamps that each model has. */
export function lampsOf(parts: Mesh[]): Lamp[] {
  return ['headlights', 'taillights'].flatMap((name) => {
    const part = parts.find((mesh) => mesh.name === name)
    if (!part) return []
    return [outerEndOf(part, name === 'headlights' ? 1 : -1)]
  })
}

/** Taxis and patrol cars also have lights on the roof, but those are closer to the middle. */
function outerEndOf({ geometry }: Mesh, outwards: 1 | -1): Lamp {
  const position = geometry.getAttribute('position')
  const points = Array.from({ length: position.count }, (_, i) => ({ along: position.getX(i), up: position.getY(i), aside: position.getZ(i) })).filter(({ up }) => up < HIGHEST)
  const outermost = Math.max(...points.map(({ aside }) => aside))
  const end = points.filter(({ aside }) => aside > outermost - OUTER_END)
  const middleOf = (values: number[]) => (Math.min(...values) + Math.max(...values)) / 2
  return {
    along: middleOf(end.map(({ along }) => along)) + outwards * STANDS_OUT,
    up: middleOf(end.map(({ up }) => up)),
    aside: outermost - SIZE.aside / 2 + STANDS_OUT,
  }
}

/** The blinking lights of the vehicles that are about to turn, one in front and one behind. */
export class Indicators extends InstancedMesh {
  private readonly lamps: Record<VehicleKind, Lamp[]>
  private readonly capacity: number

  constructor(lamps: Record<VehicleKind, Lamp[]>, vehicles: number) {
    super(new BoxGeometry(SIZE.along, SIZE.up, SIZE.aside), new MeshBasicMaterial({ color: AMBER }), vehicles * 2)
    this.lamps = lamps
    this.capacity = vehicles * 2
    this.instanceMatrix.setUsage(DynamicDrawUsage)
    this.frustumCulled = false
    this.count = 0
  }

  begin() {
    this.count = 0
  }

  draw({ kind, x, y, z, heading, pitch, signal }: VehiclePose) {
    const isLit = ((performance.now() / 1000) * BLINKS_PER_SECOND) % 1 < 0.5
    if (!signal || !isLit || this.count + 2 > this.capacity) return
    const side = signal === 'right' ? 1 : -1
    const [dx, dz] = [Math.cos(heading), Math.sin(heading)]
    for (const { along, up, aside } of this.lamps[kind]) {
      placeInstance(this, this.count++, x + dx * along - dz * aside * side, y + up + Math.sin(pitch) * along, z + dz * along + dx * aside * side, heading)
    }
  }

  end() {
    this.instanceMatrix.needsUpdate = true
  }
}
