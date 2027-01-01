import { writeFile } from 'node:fs/promises'
import { STREET_RULES } from '../src/streets/street-rules.ts'
import type { Street } from '../src/streets/street.ts'
import { positionAt } from '../src/streets/walk-along.ts'
import { type InspectedCity, loadCity, type WallKind } from './load-city.ts'

/** Walks the middle of every street and reports whatever would stop someone: node inspection/walk-every-street.ts [report] */
const STEP = 1
const KNEES = 0.4
const BODY = 0.3
const CAR = 0.95
const HIGHEST_STEP = 0.45
const STEEPEST = 0.35

interface Problem {
  problem: string
  street: string
  kind: Street['kind']
  x: number
  z: number
  /** Metres of street affected. */
  metres: number
  size: number
}

const city = await loadCity()
const problems = city.streets.flatMap((street) => inspect(street, city))
const total = city.streets.reduce((sum, { length }) => sum + length, 0)
const summary = Object.entries(Object.groupBy(problems, ({ problem }) => problem)).map(([problem, found]) => ({
  problem,
  places: found!.length,
  streets: new Set(found!.map(({ street, x, z }) => street || `${x},${z}`)).size,
  metres: Math.round(found!.reduce((sum, { metres }) => sum + metres, 0)),
}))
console.log(`${city.streets.length} streets, ${Math.round(total / 1000)} km`)
console.table(summary)
if (process.argv[2]) await writeFile(process.argv[2], JSON.stringify(problems))

function inspect(street: Street, { footing, terrain, walls }: InspectedCity): Problem[] {
  const found = new Map<string, Problem>()
  const report = (problem: string, x: number, z: number, size: number) => {
    const known = found.get(problem)
    if (known) {
      known.metres += STEP
      if (size > known.size) Object.assign(known, { x: Math.round(x), z: Math.round(z), size })
    } else found.set(problem, { problem, street: street.name, kind: street.kind, x: Math.round(x), z: Math.round(z), metres: STEP, size })
  }
  const radius = STREET_RULES[street.kind].cars && street.width >= 3 ? CAR : BODY
  let y = street.deck?.[0] ?? terrain.heightAt(street.path[0], street.path[1])
  let last = y
  for (let along = 0; along <= street.length; along += STEP) {
    const { x, z, heading } = positionAt(street.path, along)
    y = footing.heightAt(x, z, y)
    const step = Math.abs(y - last)
    if (street.kind !== 'steps' && along > 0) {
      if (step > HIGHEST_STEP) report('jump in height', x, z, step)
      else if (step / STEP > STEEPEST) report('too steep', x, z, step)
    }
    if (footing.isWater(x, z, y)) report('under water', x, z, 0)
    for (const [kind, collisions] of Object.entries(walls) as [WallKind, (typeof walls)[WallKind]][]) {
      if (collisions.pushOut(x, z, radius, y + KNEES)) report(`${kind} in the way`, x, z, 0)
    }
    if (isBlocked(street, x, z, heading, y)) report('no way through', x, z, 0)
    last = y
  }
  return [...found.values()]

  /** Whether nobody fits anywhere between the two sides of the street. */
  function isBlocked({ width }: Street, x: number, z: number, heading: number, y: number): boolean {
    const reach = Math.max(width / 2, BODY)
    for (let aside = 0; aside <= reach; aside += BODY) {
      for (const side of [aside, -aside]) {
        const [px, pz] = [x - Math.sin(heading) * side, z + Math.cos(heading) * side]
        if (!Object.values(walls).some((collisions) => collisions.pushOut(px, pz, BODY, y + KNEES))) return false
      }
    }
    return true
  }
}
