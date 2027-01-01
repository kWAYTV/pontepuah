import { STREET_RULES } from '../streets/street-rules.ts'
import type { StreetNetwork, StreetPosition } from '../streets/street-network.ts'
import type { Street } from '../streets/street.ts'

/** x, z pairs in metres. */
export type Route = number[]

const SEARCH_RADIUS = 250
const WRONG_WAY_PENALTY = 6
const NO_CARS_PENALTY = 5

/** The quickest way between two points. Drivers avoid pedestrian streets and one-way streets the wrong way. */
export function findRoute(
  streets: StreetNetwork,
  from: { x: number; z: number },
  to: { x: number; z: number },
  isDriving: boolean,
): Route {
  const start = streets.nearest(from.x, from.z, SEARCH_RADIUS)
  const end = streets.nearest(to.x, to.z, SEARCH_RADIUS)
  if (!start || !end) return []
  if (start.street === end.street) return [start.x, start.z, end.x, end.z]

  const costs = new Map<number, number>()
  const arrivals = new Map<number, { street: Street; previous: number }>()
  const queue = new Queue()
  const reach = (junction: number, cost: number) => {
    if (cost >= (costs.get(junction) ?? Infinity)) return false
    costs.set(junction, cost)
    queue.add(junction, cost)
    return true
  }
  reach(start.street.from, start.along)
  reach(start.street.to, start.street.length - start.along)

  const goals = new Set([end.street.from, end.street.to])
  let goal: number | undefined
  for (let junction = queue.take(); junction !== undefined; junction = queue.take()) {
    if (goals.has(junction)) {
      goal = junction
      break
    }
    for (const street of streets.at(junction)) {
      const forward = street.from === junction
      const next = forward ? street.to : street.from
      const cost = costs.get(junction)! + costOf(street, forward, isDriving)
      if (reach(next, cost)) arrivals.set(next, { street, previous: junction })
    }
  }
  return goal === undefined ? [] : assemble(start, end, goal, arrivals)
}

export function routeLength(route: Route): number {
  let length = 0
  for (let i = 2; i < route.length; i += 2) length += Math.hypot(route[i] - route[i - 2], route[i + 1] - route[i - 1])
  return length
}

function costOf(street: Street, forward: boolean, isDriving: boolean): number {
  const { cars } = STREET_RULES[street.kind]
  if (!isDriving) return street.length
  const pace = street.length * (50 / Math.max(street.speedLimit, 20))
  return pace * (cars ? 1 : NO_CARS_PENALTY) * (street.oneway && !forward ? WRONG_WAY_PENALTY : 1)
}

function assemble(
  start: StreetPosition,
  end: StreetPosition,
  goal: number,
  arrivals: Map<number, { street: Street; previous: number }>,
): Route {
  const steps: Street[] = []
  const directions: boolean[] = []
  let junction = goal
  for (let arrival = arrivals.get(junction); arrival; arrival = arrivals.get(junction)) {
    steps.unshift(arrival.street)
    directions.unshift(arrival.street.to === junction)
    junction = arrival.previous
  }
  const route: Route = [start.x, start.z]
  steps.forEach(({ path }, i) => {
    const count = path.length / 2
    for (let k = 0; k < count; k++) {
      const point = (directions[i] ? k : count - 1 - k) * 2
      route.push(path[point], path[point + 1])
    }
  })
  route.push(end.x, end.z)
  return route
}

/** Gives back the cheapest junction first. */
class Queue {
  private readonly heap: { junction: number; cost: number }[] = []

  add(junction: number, cost: number) {
    const { heap } = this
    let i = heap.push({ junction, cost }) - 1
    while (i > 0) {
      const parent = (i - 1) >> 1
      if (heap[parent].cost <= heap[i].cost) break
      ;[heap[parent], heap[i]] = [heap[i], heap[parent]]
      i = parent
    }
  }

  take(): number | undefined {
    const { heap } = this
    const first = heap[0]
    const last = heap.pop()
    if (!first || !last) return undefined
    if (heap.length > 0) {
      heap[0] = last
      this.sink()
    }
    return first.junction
  }

  private sink() {
    const { heap } = this
    for (let i = 0; ; ) {
      const children = [i * 2 + 1, i * 2 + 2].filter((child) => child < heap.length)
      const cheapest = children.sort((a, b) => heap[a].cost - heap[b].cost)[0]
      if (cheapest === undefined || heap[cheapest].cost >= heap[i].cost) return
      ;[heap[cheapest], heap[i]] = [heap[i], heap[cheapest]]
      i = cheapest
    }
  }
}
