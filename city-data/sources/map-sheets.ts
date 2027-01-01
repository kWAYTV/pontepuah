import { HALF_SIZE } from '../../city-format/area.ts'
import { type Point, toUtm } from '../geography/projection.ts'

const SHEET_SIZE = 1000
const PER_SIDE = Math.ceil((HALF_SIZE * 2) / SHEET_SIZE)

/** The area cut into squares of 1 km, small enough for one download each. */
interface MapSheet {
  name: string
  west: number
  south: number
  east: number
  north: number
}

export const MAP_SHEETS: MapSheet[] = Array.from({ length: PER_SIDE ** 2 }, (_, index) => {
  const column = index % PER_SIDE
  const row = Math.floor(index / PER_SIDE)
  const { easting, northing } = toUtm({ x: -HALF_SIZE + column * SHEET_SIZE, z: -HALF_SIZE + row * SHEET_SIZE })
  return { name: `${column}-${row}`, west: easting, north: northing, east: easting + SHEET_SIZE, south: northing - SHEET_SIZE }
})

/** The sheet a point falls on, and how far across and down it is, from 0 to 1. */
export function findOnSheet({ x, z }: Point): { sheet: number; across: number; down: number } | undefined {
  const column = Math.floor((x + HALF_SIZE) / SHEET_SIZE)
  const row = Math.floor((z + HALF_SIZE) / SHEET_SIZE)
  if (column < 0 || row < 0 || column >= PER_SIDE || row >= PER_SIDE) return undefined
  return {
    sheet: row * PER_SIDE + column,
    across: (x + HALF_SIZE) / SHEET_SIZE - column,
    down: (z + HALF_SIZE) / SHEET_SIZE - row,
  }
}
