import { addWallSegment } from '../buildings/wall-segments.ts'
import type { Street } from './street.ts'

interface RailEnd {
  x: number
  y: number
  z: number
}

export interface RailPiece {
  a: RailEnd
  b: RailEnd
}

export const RAIL_HEIGHT = 0.95
export const KERB = 0.35

const PIECE = 2
const DECK_THICKNESS = 0.7
/** Deep enough to reach the ground beside any retaining wall. */
export const EMBANKMENT_DEPTH = 6

/** The railings of both sides of a bridge, except where another street joins from the side. */
export function railBridge({ path, deck, width, railGaps }: Street): RailPiece[] {
  const reach = width / 2 + KERB
  const rails: RailPiece[] = []
  let walked = 0
  for (let i = 2; i < path.length; i += 2) {
    const [ax, az, bx, bz] = path.slice(i - 2, i + 2)
    const length = Math.hypot(bx - ax, bz - az)
    if (length === 0) continue
    const [dx, dz] = [(bx - ax) / length, (bz - az) / length]
    const [startHeight, endHeight] = [deck![i / 2 - 1], deck![i / 2]]
    const parts = Math.ceil(length / PIECE)
    for (const side of [-1, 1]) {
      const at = (share: number) => ({
        x: ax + dx * length * share - dz * reach * side,
        y: startHeight + (endHeight - startHeight) * share,
        z: az + dz * length * share + dx * reach * side,
      })
      for (let k = 0; k < parts; k++) {
        const [start, end] = [walked + (length * k) / parts, walked + (length * (k + 1)) / parts]
        const isOpen = railGaps.some((gap) => gap.side === side && gap.start < end && gap.end > start)
        if (!isOpen) rails.push({ a: at(k / parts), b: at((k + 1) / parts) })
      }
    }
    walked += length
  }
  return rails
}

/** What stops people and cars at the railings. */
export function wallsOfRails(rails: RailPiece[], { isEmbankment }: Street, left: number, top: number): number[] {
  const walls: number[] = []
  const depth = isEmbankment ? EMBANKMENT_DEPTH : DECK_THICKNESS
  for (const { a, b } of rails) {
    const height = (a.y + b.y) / 2
    addWallSegment(walls, [a.x - left, a.z - top, b.x - left, b.z - top], height + RAIL_HEIGHT, height - depth)
  }
  return walls
}
