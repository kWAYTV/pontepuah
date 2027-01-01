import { HALF_SIZE, isInsideArea, WATER_LEVEL } from '../../city-format/area.ts'
import type { TreeKind } from '../../city-format/city.ts'
import type { HeightGrid } from '../geography/height-grid.ts'
import { contains } from '../geography/polygon.ts'
import { fromLatLon, type LatLon, type Point } from '../geography/projection.ts'
import type { MapElement } from '../sources/openstreetmap.ts'
import type { SurfaceLookup } from '../sources/surface-heights.ts'
import type { LandArea } from '../ground/land.ts'
import type { NearbyStreets } from '../streets/nearby-streets.ts'
import { standBesideRoad } from '../streets/roadside.ts'
import type { OccupiedGround } from './occupied-ground.ts'

export interface Tree extends Point {
  kind: TreeKind
  height: number
}

const SPACING = 2.5
const LOWEST_TREE = 3.5
const TALLEST_TREE = 32
const TYPICAL_TREE = 6
const CROWN_CELL = 10
/** From the kerb to the trunk. */
const TREE_PIT = 0.9

/** Every tree the laser survey saw, one per crown, plus the ones on the map that are too young to show in it. */
export function findTrees(
  elements: MapElement[],
  land: LandArea[],
  occupied: OccupiedGround,
  streets: NearbyStreets,
  terrain: HeightGrid,
  heightAt: SurfaceLookup,
): Tree[] {
  const crowns = new Crowns()
  const woods = land.filter(({ kind }) => kind === 'forest')
  const isInWoods = (point: Point) => woods.some(({ ring }) => contains(ring, point))
  const grow = (point: Point, height: number) => {
    const wooded = isInWoods(point)
    if (!crowns.claim(point, crownRadius(height, wooded))) return []
    return [{ ...point, height, kind: wooded ? forestKind(point, height) : ('broadleaf' as const) }]
  }

  const mapped = elements
    .filter(({ tags }) => tags?.natural === 'tree')
    .map((element) => fromLatLon(element as LatLon))
    .filter(({ x, z }) => isInsideArea(x, z))
    .flatMap((point) => standBesideRoad(point, streets, (place) => occupied.isBuilt(place)) ?? [])
    .flatMap((point) => grow(point, Math.max(heightAt(point), TYPICAL_TREE)))
  const surveyed = tops(heightAt)
    .filter(({ point }) => !occupied.has(point) && terrain.at(point) > WATER_LEVEL + 0.3)
    .flatMap(({ point, height }) => {
      const place = onPavement(point, streets)
      return occupied.has(place) ? [] : grow(place, height)
    })
  return [...mapped, ...surveyed]
}

/** Trees on a pavement grow in line beside the kerb, and leave the rest for walking. */
function onPavement(point: Point, streets: NearbyStreets): Point {
  const nearest = streets.nearest(point)
  if (!nearest) return point
  const { street, side, middle, fromMiddle, beyondKerb } = nearest
  const isShared = street.kind === 'pedestrian' || street.kind === 'living'
  if (isShared || !street.sidewalks || beyondKerb > street.sidewalks[side]) return point
  const away = (fromMiddle - beyondKerb + TREE_PIT) / fromMiddle
  return { x: middle.x + (point.x - middle.x) * away, z: middle.z + (point.z - middle.z) * away }
}

/** Measured points that could be the top of a tree, tallest first. */
function tops(heightAt: SurfaceLookup): { point: Point; height: number }[] {
  const found: { point: Point; height: number }[] = []
  for (let x = -HALF_SIZE + SPACING / 2; x < HALF_SIZE; x += SPACING) {
    for (let z = -HALF_SIZE + SPACING / 2; z < HALF_SIZE; z += SPACING) {
      const height = heightAt({ x, z })
      if (height >= LOWEST_TREE && height <= TALLEST_TREE) found.push({ point: { x, z }, height })
    }
  }
  return found.sort((a, b) => b.height - a.height)
}

function crownRadius(height: number, wooded: boolean): number {
  return Math.min(Math.max(height * 0.55, 5), CROWN_CELL) * (wooded ? 1 : 0.9)
}

/** Galician woods are mostly eucalyptus, with stands of pine. */
function forestKind({ x, z }: Point, height: number): TreeKind {
  const patch = Math.sin(Math.floor(x / 90) * 127.1 + Math.floor(z / 90) * 311.7) * 43758.5453
  if (patch - Math.floor(patch) < 0.25) return 'pine'
  return height > 12 ? 'eucalyptus' : 'broadleaf'
}

/** Keeps trees from growing inside each other. */
class Crowns {
  private readonly cells = new Map<string, Point[]>()

  claim(point: Point, radius: number): boolean {
    const column = Math.floor(point.x / CROWN_CELL)
    const row = Math.floor(point.z / CROWN_CELL)
    for (let c = column - 1; c <= column + 1; c++) {
      for (let r = row - 1; r <= row + 1; r++) {
        const near = this.cells.get(`${c},${r}`)
        if (near?.some(({ x, z }) => Math.hypot(x - point.x, z - point.z) < radius)) return false
      }
    }
    const key = `${column},${row}`
    this.cells.set(key, [...(this.cells.get(key) ?? []), point])
    return true
  }
}
