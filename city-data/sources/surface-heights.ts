import type { Point } from '../geography/projection.ts'
import { parseAsciiGrid } from './ascii-grid.ts'
import { download } from './download.ts'
import { findOnSheet, MAP_SHEETS } from './map-sheets.ts'
import { mapInParallel } from './parallel.ts'

const SERVICE = 'https://wcs-mds.idee.es/mds'
const COVERAGES = { buildings: 'mdsn_e025', plants: 'mdsn_v025' }
const PROJECTION = 'http://www.opengis.net/def/crs/EPSG/0/25829'
const PARALLEL_DOWNLOADS = 5
const TALLEST = 90

/** Metres above the ground, or 0 where there is nothing. */
export type SurfaceLookup = (point: Point) => number

/** How tall buildings or plants are, measured by IGN from a plane with lasers every 2.5 m. */
export async function readSurfaceHeights(kind: keyof typeof COVERAGES): Promise<SurfaceLookup> {
  const grids = await mapInParallel(MAP_SHEETS, PARALLEL_DOWNLOADS, async ({ name, west, south, east, north }) => {
    const url =
      `${SERVICE}?service=WCS&version=2.0.1&request=GetCoverage&CoverageId=${COVERAGES[kind]}` +
      `&subset=x(${west.toFixed(2)},${east.toFixed(2)})&subset=y(${south.toFixed(2)},${north.toFixed(2)})` +
      `&subsettingcrs=${PROJECTION}&outputcrs=${PROJECTION}&format=application/asc`
    const file = await download(`${kind}-heights/${name}.asc`, url)
    return parseAsciiGrid(file.toString('latin1'), `${kind} ${name}`)
  })
  return (point) => {
    const place = findOnSheet(point)
    if (!place) return 0
    const { columns, rows, values } = grids[place.sheet]
    const height = values[Math.floor(place.down * rows) * columns + Math.floor(place.across * columns)]
    return height > 0 && height < TALLEST ? height : 0
  }
}
