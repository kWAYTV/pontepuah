import type { Point } from '../geography/projection.ts'
import type { StreetProfile } from './street-profile.ts'
import type { Street } from './streets.ts'

interface Station extends Point {
  street: Street
  height: number
  /** What has to be added to its height. */
  change: number
  isJoined: boolean
}

const CELL = 12
const ROUNDS = 120
/** Streets farther apart in height than this are on different levels on purpose, with a wall between them unless they meet. */
const SEPARATE = { meeting: 2.5, apart: 0.8 }
const TOUCHING = 0.5
/** A hill can slope this much from one street to the one it touches. */
const ACROSS = 0.13
/** How much of a change is left at the next point of a street that touches no other. */
const FADE = 0.985
/** Steeper than this is a mistake of the survey: a wall, a parked lorry or a bridge that was removed. */
const STEEPEST = { cars: 0.22, others: 0.32 }
const FOR_CARS_FROM = 3

/** Streets that touch each other are at one level where they do, and none is steeper than a real one, whatever bumps the survey has. */
export function joinLevels(profiles: Map<Street, StreetProfile>): Map<Street, StreetProfile> {
  const lines = [...profiles].map(([street, { points, heights }]) =>
    points.map(({ x, z }, i): Station => ({ street, x, z, height: heights[i], change: 0, isJoined: false })),
  )
  const pairs = findTouching(lines.flat())
  for (const pair of pairs) for (const station of pair) station.isJoined = true
  for (let round = 0; round < ROUNDS; round++) {
    for (const [a, b] of pairs) {
      const step = a.height + a.change - b.height - b.change
      const excess = Math.abs(step) - ACROSS * Math.hypot(a.x - b.x, a.z - b.z)
      if (excess <= 0) continue
      a.change -= (Math.sign(step) * excess) / 2
      b.change += (Math.sign(step) * excess) / 2
    }
    for (const line of lines) {
      spread(line)
      easeSlopes(line)
    }
  }
  return new Map([...profiles].map(([street, { points }], i) => [street, { points, heights: lines[i].map(({ height, change }) => height + change) }]))
}

/** Changes go on along the street little by little, so that they make slopes instead of steps. */
function spread(line: Station[]) {
  const before = line.map(({ change }) => change)
  line.forEach((station, i) => {
    const around = ((before[i - 1] ?? before[i]) + (before[i + 1] ?? before[i])) / 2
    station.change = (station.isJoined ? before[i] * 0.7 + around * 0.3 : around) * FADE
  })
}

function easeSlopes(line: Station[]) {
  if (line[0].street.kind === 'steps') return
  const steepest = line[0].street.width >= FOR_CARS_FROM ? STEEPEST.cars : STEEPEST.others
  for (let i = 1; i < line.length; i++) {
    const [a, b] = [line[i - 1], line[i]]
    const rise = b.height + b.change - a.height - a.change
    const excess = Math.abs(rise) - steepest * Math.hypot(b.x - a.x, b.z - a.z)
    if (excess <= 0) continue
    a.change += (Math.sign(rise) * excess) / 2
    b.change -= (Math.sign(rise) * excess) / 2
  }
}

function findTouching(stations: Station[]): [Station, Station][] {
  const cells = Map.groupBy(stations, ({ x, z }) => `${Math.floor(x / CELL)},${Math.floor(z / CELL)}`)
  return stations.flatMap((station) => {
    const pairs: [Station, Station][] = []
    for (const dx of [-CELL, 0, CELL]) {
      for (const dz of [-CELL, 0, CELL]) {
        for (const other of cells.get(`${Math.floor((station.x + dx) / CELL)},${Math.floor((station.z + dz) / CELL)}`) ?? []) {
          if (touch(station, other)) pairs.push([station, other])
        }
      }
    }
    return pairs
  })
}

function touch(a: Station, b: Station): boolean {
  if (a.street === b.street || a.street.kind === 'steps' || b.street.kind === 'steps') return false
  const isMeeting = a.street.nodes.some((node) => b.street.nodes.includes(node))
  if (Math.abs(a.height - b.height) > (isMeeting ? SEPARATE.meeting : SEPARATE.apart)) return false
  return Math.hypot(a.x - b.x, a.z - b.z) < (a.street.width + b.street.width) / 2 + TOUCHING
}
