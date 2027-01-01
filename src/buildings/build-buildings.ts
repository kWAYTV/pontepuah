import { UNITS_PER_METRE } from '../../city-format/area.ts'
import type { BuildingRecord } from '../../city-format/city.ts'
import type { BarrierMesh } from '../barriers/barrier-mesh.ts'
import type { MeshData } from '../geometry/mesh-data.ts'
import { decodePath, type Path } from '../geometry/path.ts'
import { type HeightPatch, heightInPatch } from '../ground/height-patch.ts'
import { buildCeiling, buildRoof } from './build-roof.ts'
import { buildWalls } from './build-walls.ts'
import { BuildingMesh, type Surface } from './building-mesh.ts'
import { planFacade } from './facade-plan.ts'
import { addWallSegment } from './wall-segments.ts'
import { colorOf, wallColor } from './building-looks.ts'

const FOUNDATION = 1.5
/** Street passages and venues take the whole floors that fit in this height, and at least one. */
const PASSAGE = 3
const THINNEST_ABOVE = 0.5
const NO_WALLS: ReadonlySet<number> = new Set()

interface Buildings {
  mesh: MeshData
  walls: number[]
}

/** Adds the balconies and eaves to `trim`, which has the material for railings. */
export function buildBuildings(records: BuildingRecord[], heights: HeightPatch, trim: BarrierMesh): Buildings {
  const mesh = new BuildingMesh()
  const walls: number[] = []
  for (const record of records) {
    const rings = record.rings.map(decodePath)
    const { top, foot, lintel, passages } = buildBuilding(mesh, trim, record, rings, heights)
    rings.forEach((ring, i) => wallIn(walls, ring, top, (wall) => (i === 0 && passages.has(wall) ? lintel : foot)))
  }
  return { mesh: mesh.toMeshData(), walls }
}

function buildBuilding(mesh: BuildingMesh, trim: BarrierMesh, record: BuildingRecord, rings: Path[], heights: HeightPatch) {
  const { lowest, average } = groundUnder(rings[0], heights)
  const top = average + record.height / UNITS_PER_METRE
  const foot = lowest - FOUNDATION
  const seed = Math.abs(Math.round(rings[0][0] * 31 + rings[0][1] * 17)) % 251
  const plan = planFacade(record, seed)
  const color = record.wall ? colorOf(record.wall) : wallColor(record.style, seed)
  const surface: Surface = { material: plan.material, color, frame: plan.frame, seed }
  const outer = new Set(record.blind)
  const passages = new Set(record.passages)
  const floorHeight = (top - average) / plan.floors.length
  const openFloors = Math.ceil(PASSAGE / floorHeight)
  const lintel = Math.min(average + openFloors * floorHeight, top - THINNEST_ABOVE)
  rings.forEach((ring, i) => {
    const shape = { ring, isCourtyard: i > 0, blind: i > 0 ? NO_WALLS : outer, passages: i > 0 ? NO_WALLS : passages, foot, base: average, openFloors, lintel, top }
    buildWalls(mesh, trim, shape, plan, surface)
  })
  buildRoof(mesh, rings, top, { ...surface, material: record.tiled ? 'roof-tiles' : 'flat-roof', color: colorOf(record.roof) })
  if (passages.size > 0) buildCeiling(mesh, rings, lintel, { ...surface, material: 'flat-roof' })
  return { top, foot, lintel, passages }
}

function groundUnder(ring: Path, heights: HeightPatch) {
  let lowest = Infinity
  let total = 0
  for (let i = 0; i < ring.length; i += 2) {
    const height = heightInPatch(heights, ring[i], ring[i + 1])
    lowest = Math.min(lowest, height)
    total += height
  }
  return { lowest, average: total / (ring.length / 2) }
}

function wallIn(walls: number[], ring: Path, top: number, footOf: (wall: number) => number) {
  for (let i = 0; i < ring.length; i += 2) {
    const next = (i + 2) % ring.length
    addWallSegment(walls, [ring[i], ring[i + 1], ring[next], ring[next + 1]], top, footOf(i / 2))
  }
}
