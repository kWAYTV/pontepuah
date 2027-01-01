import { readdir, readFile } from 'node:fs/promises'
import { join } from 'node:path'
import { TILE_SIZE, tileOrigin, UNITS_PER_METRE } from '../city-format/area.ts'
import type { LandmarkRecord, StreetsFile, TileFile } from '../city-format/city.ts'
import { decodeStreets, type Street } from '../src/streets/street.ts'

/** Lists the trees, lamps, benches and parked cars that stand on a roadway: node inspection/find-road-obstacles.ts */
const CITY = join(import.meta.dirname, '../public/city')
/** Room that has to be free on each side of the middle of any street. */
const NARROWEST = 1
const SHOWN = 12

const streets = decodeStreets(await read<StreetsFile>('streets.json')).filter(({ deck }) => !deck)
const found: { what: string; street: string; kind: Street['kind']; x: number; z: number; inside: number }[] = []
for (const name of await readdir(join(CITY, 'tiles'))) {
  const [column, row] = name.replace('.json', '').split('-').map(Number)
  const [left, top] = [tileOrigin(column), tileOrigin(row)]
  const nearby = streets.filter(({ bounds }) => bounds.maxX > left && bounds.minX < left + TILE_SIZE && bounds.maxZ > top && bounds.minZ < top + TILE_SIZE)
  const { trees, furniture, parked } = await read<TileFile>(`tiles/${name}`)
  for (const values of Object.values(trees)) check('tree', values)
  for (const [kind, values] of Object.entries(furniture)) check(kind, values)
  for (const values of Object.values(parked)) check('parked car', values)

  function check(what: string, values: number[]) {
    for (let i = 0; i < values.length; i += 3) report(what, left + values[i] / UNITS_PER_METRE, top + values[i + 1] / UNITS_PER_METRE, nearby)
  }
}
for (const { id, x, z, floors } of await read<LandmarkRecord[]>('landmarks.json')) if (!floors) report(`landmark ${id}`, x, z, streets)

console.table(Object.entries(Object.groupBy(found, ({ what }) => what)).map(([what, places]) => ({ what, 'on a roadway': places!.length })))
console.table(found.sort((a, b) => b.inside - a.inside).slice(0, SHOWN))

function report(what: string, x: number, z: number, near: Street[]) {
  for (const { path, width, kind, name } of near) {
    const inside = Math.max(width / 2, NARROWEST) - distanceTo(path, x, z)
    if (inside <= 0) continue
    found.push({ what, street: name, kind, x: Math.round(x), z: Math.round(z), inside: Math.round(inside * 10) / 10 })
    return
  }
}

function distanceTo(path: Street['path'], x: number, z: number): number {
  let nearest = Infinity
  for (let i = 2; i < path.length; i += 2) {
    const [ax, az] = [path[i - 2], path[i - 1]]
    const [dx, dz] = [path[i] - ax, path[i + 1] - az]
    const t = Math.min(Math.max(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1), 0), 1)
    nearest = Math.min(nearest, Math.hypot(ax + dx * t - x, az + dz * t - z))
  }
  return nearest
}

async function read<T>(name: string): Promise<T> {
  return JSON.parse(await readFile(join(CITY, name), 'utf8'))
}
