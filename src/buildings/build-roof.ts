import earcut from 'earcut'
import type { Path } from '../geometry/path.ts'
import type { BuildingMesh, Surface } from './building-mesh.ts'

const PITCH = 0.42
const LONGEST_PITCHED_SPAN = 16
const UP = [0, 1, 0]
const DOWN = [0, -1, 0]

export function buildRoof(mesh: BuildingMesh, rings: Path[], eaves: number, surface: Surface) {
  if (surface.material !== 'roof-tiles') buildFlatRoof(mesh, rings, eaves, surface)
  else if (hasRidge(rings)) buildRidgeRoof(mesh, rings[0], eaves, surface)
  else if (rings.length === 1 && isVisibleFromMiddle(rings[0])) buildPointedRoof(mesh, rings[0], eaves, surface)
  else buildFlatRoof(mesh, rings, eaves, surface)
}

/** What people see above them in a passage. */
export function buildCeiling(mesh: BuildingMesh, rings: Path[], height: number, surface: Surface) {
  buildFlatRoof(mesh, rings, height, surface, false)
}

function buildFlatRoof(mesh: BuildingMesh, rings: Path[], height: number, surface: Surface, isSeenFromAbove = true) {
  const points = rings.flatMap((ring) => [...ring])
  const holes: number[] = []
  let start = 0
  for (const ring of rings.slice(0, -1)) holes.push((start += ring.length / 2))
  const vertices: number[] = []
  for (let i = 0; i < points.length; i += 2) {
    vertices.push(mesh.vertex({ position: [points[i], height, points[i + 1]], bay: [points[i], points[i + 1]] }, isSeenFromAbove ? UP : DOWN, surface))
  }
  const triangles = earcut(points, holes)
  for (let i = 0; i < triangles.length; i += 3) {
    const [a, b, c] = [triangles[i], triangles[i + 1], triangles[i + 2]]
    const faces = facesUp(points, a, b, c) === isSeenFromAbove
    mesh.triangle(vertices[a], vertices[faces ? b : c], vertices[faces ? c : b])
  }
}

/** Houses with four corners get a hipped roof along their long side. */
function hasRidge(rings: Path[]): boolean {
  if (rings.length !== 1 || rings[0].length !== 8) return false
  const sides = sidesOf(rings[0])
  const [first, second] = [(sides[0] + sides[2]) / 2, (sides[1] + sides[3]) / 2]
  const isRegular = Math.abs(sides[0] - sides[2]) < first * 0.35 && Math.abs(sides[1] - sides[3]) < second * 0.35
  return isRegular && Math.min(first, second) > 2.5 && Math.min(first, second) < LONGEST_PITCHED_SPAN
}

function buildRidgeRoof(mesh: BuildingMesh, ring: Path, eaves: number, surface: Surface) {
  const sides = sidesOf(ring)
  const firstIsLong = sides[0] + sides[2] >= sides[1] + sides[3]
  const corner = (i: number) => {
    const k = ((i + (firstIsLong ? 0 : 1)) % 4) * 2
    return [ring[k], eaves, ring[k + 1]]
  }
  const [a, b, c, d] = [corner(0), corner(1), corner(2), corner(3)]
  const long = Math.max(sides[0] + sides[2], sides[1] + sides[3]) / 2
  const short = Math.min(sides[0] + sides[2], sides[1] + sides[3]) / 2
  const ridge = eaves + (short / 2) * PITCH
  const inset = Math.min(short / 2 / long, 0.48)
  const west = middle(a, d)
  const east = middle(b, c)
  const ridgeWest = [west[0] + (east[0] - west[0]) * inset, ridge, west[2] + (east[2] - west[2]) * inset]
  const ridgeEast = [east[0] + (west[0] - east[0]) * inset, ridge, east[2] + (west[2] - east[2]) * inset]
  face(mesh, [a, b, ridgeEast, ridgeWest], surface)
  face(mesh, [c, d, ridgeWest, ridgeEast], surface)
  face(mesh, [b, c, ridgeEast], surface)
  face(mesh, [d, a, ridgeWest], surface)
}

/** Slopes that meet over the middle, for tiled buildings with any other shape. */
function buildPointedRoof(mesh: BuildingMesh, ring: Path, eaves: number, surface: Surface) {
  const [x, z] = middleOf(ring)
  const corners = Array.from({ length: ring.length / 2 }, (_, i) => [ring[i * 2], eaves, ring[i * 2 + 1]])
  const reach = Math.min(...corners.map((corner) => Math.hypot(corner[0] - x, corner[2] - z)))
  const peak = [x, eaves + Math.min(reach, LONGEST_PITCHED_SPAN / 2) * PITCH, z]
  corners.forEach((corner, i) => face(mesh, [corner, corners[(i + 1) % corners.length], peak], surface))
}

/** Whether straight lines from the middle reach every corner without leaving the shape. */
function isVisibleFromMiddle(ring: Path): boolean {
  const [x, z] = middleOf(ring)
  let turns = 0
  for (let i = 0, j = ring.length - 2; i < ring.length; j = i, i += 2) {
    turns += Math.sign((ring[j] - x) * (ring[i + 1] - z) - (ring[i] - x) * (ring[j + 1] - z))
  }
  return Math.abs(turns) === ring.length / 2
}

function middleOf(ring: Path): [x: number, z: number] {
  let [x, z] = [0, 0]
  for (let i = 0; i < ring.length; i += 2) {
    x += ring[i]
    z += ring[i + 1]
  }
  return [(x * 2) / ring.length, (z * 2) / ring.length]
}

function face(mesh: BuildingMesh, corners: number[][], surface: Surface) {
  const [a, b, c] = corners
  const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]]
  const v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]]
  const cross = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
  const length = Math.hypot(...cross) || 1
  const up = cross[1] >= 0 ? 1 : -1
  const normal = cross.map((value) => (value / length) * up)
  const along = Math.hypot(u[0], u[2]) || 1
  const vertices = corners.map((point) => {
    const across = ((point[0] - a[0]) * u[0] + (point[2] - a[2]) * u[2]) / along
    return mesh.vertex({ position: point, bay: [across, point[1] / PITCH] }, normal, surface)
  })
  for (let i = 2; i < vertices.length; i++) {
    mesh.triangle(vertices[0], vertices[up === 1 ? i - 1 : i], vertices[up === 1 ? i : i - 1])
  }
}

function facesUp(points: number[], a: number, b: number, c: number): boolean {
  const ux = points[b * 2] - points[a * 2]
  const uz = points[b * 2 + 1] - points[a * 2 + 1]
  const vx = points[c * 2] - points[a * 2]
  const vz = points[c * 2 + 1] - points[a * 2 + 1]
  return uz * vx - ux * vz > 0
}

function sidesOf(ring: Path): number[] {
  return [0, 1, 2, 3].map((i) => {
    const j = (i + 1) % 4
    return Math.hypot(ring[j * 2] - ring[i * 2], ring[j * 2 + 1] - ring[i * 2 + 1])
  })
}

function middle(a: number[], b: number[]): number[] {
  return [(a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2]
}
