import type { BarrierMesh, Foot } from '../barriers/barrier-mesh.ts'
import type { WallSide } from './build-walls.ts'
import type { BuildingMesh, FloorShape, Surface } from './building-mesh.ts'
import { shade } from './facade-plan.ts'

const IRON = [30, 33, 36]
const RAIL_HEIGHT = 1
const SLAB = 0.14
const BALCONY_DEPTH = 0.65
const TERRACE_DEPTH = 0.95
const GALLERY_DEPTH = 0.55
const PILLAR = 0.34

/** Adds what sticks out of one floor of a facade. */
export function decorateFloor(
  mesh: BuildingMesh,
  trim: BarrierMesh,
  side: WallSide,
  bottom: number,
  floor: FloorShape,
  bays: number,
  surface: Surface,
) {
  const stretch = (from: number, to: number) => stretchOf(side, from, to, bottom)
  const { bayWidth, kind } = floor
  switch (kind) {
    case 'balconies':
      for (let bay = 0; bay < bays; bay++) {
        const middle = (bay + 0.5) * bayWidth
        const half = Math.min(bayWidth * 0.4, 0.95)
        addBalcony(trim, stretch(middle - half, middle + half), side.normal, surface)
      }
      break
    case 'long-balcony':
      addBalcony(trim, stretch(0.25, side.length - 0.25), side.normal, surface)
      break
    case 'terrace':
      addTerrace(trim, stretch(0.3, side.length - 0.3), side.normal, surface)
      break
    case 'gallery':
      addGallery(mesh, stretch(0.1, side.length - 0.1), side.normal, floor, bays, surface)
      break
    case 'bay-gallery': {
      const width = Math.max(Math.ceil(bays / 3), 1)
      const start = Math.floor((bays - width) / 2) * bayWidth
      addGallery(mesh, stretch(start, start + width * bayWidth), side.normal, floor, width, surface)
      break
    }
    case 'columns':
    case 'arches':
      for (let bay = 0; bay <= bays; bay++) {
        const at = Math.min(Math.max(bay * bayWidth, PILLAR / 2), side.length - PILLAR / 2)
        const [a, b] = stretch(at - PILLAR / 2, at + PILLAR / 2)
        trim.block(out(a, side.normal, 0.02), out(b, side.normal, 0.02), { thickness: PILLAR, top: floor.height * 0.82, foot: 0.5 }, shade(surface.color, 0.95))
      }
  }
}

function stretchOf({ a, b, length }: WallSide, from: number, to: number, y: number): [Foot, Foot] {
  const at = (metres: number): Foot => {
    const share = Math.min(Math.max(metres / length, 0), 1)
    return { x: a.x + (b.x - a.x) * share, y, z: a.z + (b.z - a.z) * share }
  }
  return [at(from), at(to)]
}

function out({ x, y, z }: Foot, [nx, nz]: [number, number], distance: number): Foot {
  return { x: x + nx * distance, y, z: z + nz * distance }
}

function addSlab(trim: BarrierMesh, [a, b]: [Foot, Foot], normal: [number, number], depth: number, color: readonly number[]) {
  trim.block(out(a, normal, depth / 2), out(b, normal, depth / 2), { thickness: depth, top: 0.03, foot: SLAB }, color)
}

function addBalcony(trim: BarrierMesh, ends: [Foot, Foot], normal: [number, number], surface: Surface) {
  if (Math.hypot(ends[1].x - ends[0].x, ends[1].z - ends[0].z) < 0.6) return
  addSlab(trim, ends, normal, BALCONY_DEPTH, shade(surface.color, 0.9))
  const [a, b] = ends.map((end) => out(end, normal, BALCONY_DEPTH - 0.05))
  trim.bars(a, b, RAIL_HEIGHT, IRON)
  trim.bars(ends[0], a, RAIL_HEIGHT, IRON)
  trim.bars(b, ends[1], RAIL_HEIGHT, IRON)
}

function addTerrace(trim: BarrierMesh, ends: [Foot, Foot], normal: [number, number], surface: Surface) {
  if (Math.hypot(ends[1].x - ends[0].x, ends[1].z - ends[0].z) < 1.5) return
  addSlab(trim, ends, normal, TERRACE_DEPTH, shade(surface.color, 0.92))
  const [a, b] = ends.map((end) => out(end, normal, TERRACE_DEPTH - 0.06))
  const parapet = { thickness: 0.1, top: RAIL_HEIGHT, foot: SLAB }
  const color = shade(surface.color, 1.04).map((value) => Math.min(value, 255))
  trim.block(a, b, parapet, color)
  trim.block(ends[0], a, parapet, color)
  trim.block(b, ends[1], parapet, color)
}

/** A glazed box hung on the wall, so typical of Galicia. */
function addGallery(mesh: BuildingMesh, [a, b]: [Foot, Foot], normal: [number, number], floor: FloorShape, bays: number, surface: Surface) {
  const [c, d] = [out(a, normal, GALLERY_DEPTH), out(b, normal, GALLERY_DEPTH)]
  const width = Math.hypot(b.x - a.x, b.z - a.z)
  if (width < 1) return
  const box = { ...floor, kind: 'gallery' as const, bayWidth: width / bays }
  const top = a.y + floor.height
  const wall = (from: Foot, to: Foot, facing: number[], across: number, shape: FloorShape) =>
    mesh.quad(
      [
        { position: [from.x, from.y, from.z], bay: [0, 0] },
        { position: [to.x, to.y, to.z], bay: [across, 0] },
        { position: [to.x, top, to.z], bay: [across, 1] },
        { position: [from.x, top, from.z], bay: [0, 1] },
      ],
      facing,
      surface,
      shape,
    )
  const along = [(b.x - a.x) / width, 0, (b.z - a.z) / width]
  wall(c, d, [normal[0], 0, normal[1]], bays, box)
  const end = { ...box, bayWidth: GALLERY_DEPTH }
  wall(a, c, along.map((value) => -value), 1, end)
  wall(d, b, along, 1, end)
  const flat = { ...floor, kind: 'blank' as const }
  const corner = ({ x, z }: Foot, y: number) => ({ position: [x, y, z], bay: [0, 0] as [number, number] })
  mesh.quad([corner(a, a.y), corner(b, a.y), corner(d, a.y), corner(c, a.y)], [0, -1, 0], surface, flat)
  mesh.quad([corner(c, top), corner(d, top), corner(b, top), corner(a, top)], [0, 1, 0], surface, flat)
}
