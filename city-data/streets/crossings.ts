import type { MapElement } from '../sources/openstreetmap.ts'
import type { Street } from './streets.ts'

export interface Crossing {
  x: number
  z: number
  /** Radians, along the street. */
  heading: number
  width: number
}

const CROSSED_KINDS = new Set(['primary', 'secondary', 'tertiary', 'residential', 'trunk', 'living', 'service'])

export function readCrossings(elements: MapElement[], streets: Street[]): Crossing[] {
  const nodes = new Set(
    elements.filter(({ type, tags }) => type === 'node' && tags?.highway === 'crossing').map(({ id }) => id),
  )
  const crossings = new Map<number, Crossing>()
  for (const { kind, bridge, nodes: ids, points, width } of streets) {
    if (bridge || !CROSSED_KINDS.has(kind)) continue
    ids.forEach((id, i) => {
      if (!nodes.has(id)) return
      const before = points[Math.max(i - 1, 0)]
      const after = points[Math.min(i + 1, points.length - 1)]
      crossings.set(id, { ...points[i], heading: Math.atan2(after.z - before.z, after.x - before.x), width })
    })
  }
  return [...crossings.values()]
}
