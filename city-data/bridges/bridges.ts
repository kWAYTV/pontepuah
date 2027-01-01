import { WATER_LEVEL } from '../../city-format/area.ts'
import type { HeightGrid } from '../geography/height-grid.ts'
import type { Point } from '../geography/projection.ts'
import type { Street } from '../streets/streets.ts'

const ROUNDS = 400
const ABOVE_GROUND = 0.05
const STEEPEST_RAMP = 0.08
/** Height of the deck over the river, in metres. The Blender models are built to match. */
const DECK_LEVEL = WATER_LEVEL + 3
const DECK_LEVELS: Record<string, number> = { 'Ponte dos Tirantes': 4.5, 'Ponte do Burgo': 4.9 }

interface Joint {
  height: number
  /** Metres to the closest place where the bridge meets the ground. */
  toGround: number
  links: { end: number; length: number }[]
}

/**
 * The terrain model has no bridges, so decks are stretched between the places where they meet the ground
 * and raised over the river. Returns the height of every point of every bridge, keyed by street.
 */
export function levelBridges(streets: Street[], terrain: HeightGrid, landings: Map<number, number>): Map<Street, number[]> {
  const bridges = streets.filter((street) => street.bridge)
  const joints = connect(bridges, terrain, landings)
  const onGround = new Set(streets.filter((street) => !street.bridge).flatMap((street) => [street.from, street.to]))
  const loose = [...joints].filter(([node, { links, height }]) => links.length > 1 && (!onGround.has(node) || height < WATER_LEVEL))
  for (const [, joint] of loose) joint.toGround = Infinity

  for (let round = 0; round < ROUNDS; round++) {
    for (const [, joint] of loose) {
      let total = 0
      let weights = 0
      for (const { end, length } of joint.links) {
        const other = joints.get(end)!
        total += other.height / length
        weights += 1 / length
        joint.toGround = Math.min(joint.toGround, other.toGround + length)
      }
      joint.height = total / weights
    }
  }
  return new Map(bridges.map((street) => [street, deckOf(street, joints, terrain)]))
}

function connect(bridges: Street[], terrain: HeightGrid, landings: Map<number, number>): Map<number, Joint> {
  const joints = new Map<number, Joint>()
  const jointAt = (node: number, point: Point) => {
    const joint = joints.get(node) ?? { height: landings.get(node) ?? terrain.at(point), toGround: 0, links: [] }
    joints.set(node, joint)
    return joint
  }
  for (const { from, to, points } of bridges) {
    const length = Math.max(lengthOf(points), 0.1)
    jointAt(from, points[0]).links.push({ end: to, length })
    jointAt(to, points.at(-1)!).links.push({ end: from, length })
  }
  return joints
}

function deckOf({ name, from, to, points }: Street, joints: Map<number, Joint>, terrain: HeightGrid): number[] {
  const start = joints.get(from)!
  const end = joints.get(to)!
  const total = lengthOf(points)
  const crossesWater = points.some((point) => terrain.at(point) < WATER_LEVEL)
  const level = crossesWater ? (DECK_LEVELS[name] ?? DECK_LEVEL) : -Infinity
  let walked = 0
  return points.map((point, i) => {
    if (i > 0) walked += distance(points[i - 1], point)
    const straight = start.height + ((end.height - start.height) * walked) / total
    const toGround = Math.min(start.toGround + walked, end.toGround + total - walked)
    const raised = Math.min(level, straight + toGround * STEEPEST_RAMP)
    return Math.max(straight, raised, terrain.at(point) + ABOVE_GROUND)
  })
}

function lengthOf(points: Point[]): number {
  return points.reduce((sum, point, i) => (i === 0 ? 0 : sum + distance(points[i - 1], point)), 0)
}

function distance(a: Point, b: Point): number {
  return Math.hypot(a.x - b.x, a.z - b.z)
}
