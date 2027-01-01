import type { LatLon } from '../geography/projection.ts'
import { type Grid, parseAsciiGrid } from './ascii-grid.ts'
import { download } from './download.ts'
import { mapInParallel } from './parallel.ts'

const SERVICE = 'https://servicios.idee.es/wcs-inspire/mdt'
const COVERAGE = 'Elevacion4258_2'
const SOUTH = 42.405
const WEST = -8.68
const STEP = 0.01
const ROWS = 6
const COLUMNS = 7
const PARALLEL_DOWNLOADS = 6

export type HeightLookup = (position: LatLon) => number

/** IGN's 2 m terrain model, which leaves out buildings, trees and bridges. */
export async function readElevation(): Promise<HeightLookup> {
  const indexes = Array.from({ length: ROWS * COLUMNS }, (_, index) => index)
  const patches = await mapInParallel(indexes, PARALLEL_DOWNLOADS, (index) =>
    readPatch(Math.floor(index / COLUMNS), index % COLUMNS),
  )

  return ({ lat, lon }) => {
    const row = Math.floor((lat - SOUTH) / STEP)
    const column = Math.floor((lon - WEST) / STEP)
    const north = SOUTH + (row + 1) * STEP
    const west = WEST + column * STEP
    return interpolate(patches[row * COLUMNS + column], (north - lat) / STEP, (lon - west) / STEP)
  }
}

/** Only the service's ASCII format keeps decimals: its TIFFs round to whole metres. */
async function readPatch(row: number, column: number): Promise<Grid> {
  const range = (from: number) => `${from.toFixed(4)},${(from + STEP).toFixed(4)}`
  const url =
    `${SERVICE}?service=WCS&version=2.0.1&request=GetCoverage&CoverageId=${COVERAGE}` +
    `&subset=Lat(${range(SOUTH + row * STEP)})&subset=Long(${range(WEST + column * STEP)})&format=application/asc`
  const file = (await download(`elevation/${row}-${column}.asc`, url)).toString('latin1')
  return parseAsciiGrid(file, `elevation ${row}-${column}`)
}

function interpolate({ columns, rows, values }: Grid, southward: number, eastward: number): number {
  const row = clamp(southward * rows - 0.5, rows - 1)
  const column = clamp(eastward * columns - 0.5, columns - 1)
  const r0 = Math.floor(row)
  const c0 = Math.floor(column)
  const r1 = Math.min(r0 + 1, rows - 1)
  const c1 = Math.min(c0 + 1, columns - 1)
  const at = (r: number, c: number) => Math.max(values[r * columns + c], -5)
  const top = at(r0, c0) + (at(r0, c1) - at(r0, c0)) * (column - c0)
  const bottom = at(r1, c0) + (at(r1, c1) - at(r1, c0)) * (column - c0)
  return top + (bottom - top) * (row - r0)
}

function clamp(value: number, max: number): number {
  return Math.min(Math.max(value, 0), max)
}
