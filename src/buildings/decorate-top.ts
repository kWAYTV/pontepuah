import type { BarrierMesh, Foot } from '../barriers/barrier-mesh.ts'
import type { WallSide } from './build-walls.ts'
import type { Surface } from './building-mesh.ts'
import { type FacadePlan, shade } from './facade-plan.ts'

/** How far the edge of the roof sticks out, and how thick it is. */
const EDGES = {
  eaves: { depth: 0.55, up: 0.04, down: 0.14 },
  cornice: { depth: 0.24, up: 0.22, down: 0.2 },
  balustrade: { depth: 0.34, up: 0.06, down: 0.26 },
  setback: { depth: 0.2, up: 0.9, down: 0.1 },
}
const CLAY = [156, 112, 92]

export function decorateTop(trim: BarrierMesh, { a, b, normal: [nx, nz] }: WallSide, height: number, { top }: FacadePlan, surface: Surface) {
  const { depth, up, down } = EDGES[top]
  const at = ({ x, z }: Foot, distance: number): Foot => ({ x: x + nx * distance, y: height, z: z + nz * distance })
  const color = top === 'eaves' ? CLAY : shade(surface.color, 0.94)
  trim.block(at(a, depth / 2), at(b, depth / 2), { thickness: depth, top: up, foot: down }, color)
  if (top === 'balustrade') trim.bars(at(a, 0.1), at(b, 0.1), 0.9, shade(surface.color, 1))
}
