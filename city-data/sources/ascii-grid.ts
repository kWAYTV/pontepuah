/** Rows of heights, from north to south. */
export interface Grid {
  columns: number
  rows: number
  values: Float32Array
}

/** Reads the text grids of IGN's coverage services, which arrive wrapped in a multipart answer. */
export function parseAsciiGrid(file: string, name: string): Grid {
  const columns = Number(file.match(/ncols\s+(\d+)/)?.[1])
  const rows = Number(file.match(/nrows\s+(\d+)/)?.[1])
  const header = /^\s*(?:cellsize|dy|NODATA_value)\s+\S+[ \t]*\r?\n/gim
  let start = 0
  for (const match of file.matchAll(header)) start = match.index + match[0].length
  const end = file.indexOf('\n--wcs', start)
  const values = file.slice(start, end === -1 ? undefined : end).trim().split(/\s+/)
  if (!columns || !rows || values.length < columns * rows) throw new Error(`The grid ${name} is incomplete`)
  return { columns, rows, values: Float32Array.from(values.slice(0, columns * rows), Number) }
}
