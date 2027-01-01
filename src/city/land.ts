import type { LandFile, LandKind, SurfaceKind } from '../../city-format/city.ts'
import { decodePath, type Path, pathBounds } from '../geometry/path.ts'
import type { Bounds } from '../geometry/spatial-grid.ts'

export interface LandArea {
  kind: LandKind
  path: Path2D
  points: Path
  bounds: Bounds
  /** Only for squares. */
  surface?: SurfaceKind
}

export function decodeLand(file: LandFile): LandArea[] {
  return file.areas.map(({ kind, ring, surface }) => {
    const points = decodePath(ring)
    return { kind, points, surface, path: outline(points, kind !== 'stream'), bounds: pathBounds(points) }
  })
}

export function decodeSea(file: LandFile): Path2D {
  return outline(decodePath(file.sea), true)
}

function outline(points: Path, closed: boolean): Path2D {
  const path = new Path2D()
  for (let i = 0; i < points.length; i += 2) path.lineTo(points[i], points[i + 1])
  if (closed) path.closePath()
  return path
}
