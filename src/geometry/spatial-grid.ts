export interface Bounds {
  minX: number
  minZ: number
  maxX: number
  maxZ: number
}

/** Finds the things near a point without looking at the whole city. */
export class SpatialGrid<T> {
  private readonly cells = new Map<number, Set<T>>()
  private readonly cellSize: number

  constructor(cellSize: number) {
    this.cellSize = cellSize
  }

  add(item: T, bounds: Bounds) {
    this.eachCell(bounds, (key) => {
      const cell = this.cells.get(key)
      if (cell) cell.add(item)
      else this.cells.set(key, new Set([item]))
    })
  }

  remove(item: T, bounds: Bounds) {
    this.eachCell(bounds, (key) => {
      const cell = this.cells.get(key)
      cell?.delete(item)
      if (cell?.size === 0) this.cells.delete(key)
    })
  }

  near(x: number, z: number, radius: number): Set<T> {
    const found = new Set<T>()
    this.eachCell({ minX: x - radius, minZ: z - radius, maxX: x + radius, maxZ: z + radius }, (key) => {
      for (const item of this.cells.get(key) ?? []) found.add(item)
    })
    return found
  }

  private eachCell(bounds: Bounds, visit: (key: number) => void) {
    const lastColumn = Math.floor(bounds.maxX / this.cellSize)
    const lastRow = Math.floor(bounds.maxZ / this.cellSize)
    for (let column = Math.floor(bounds.minX / this.cellSize); column <= lastColumn; column++) {
      for (let row = Math.floor(bounds.minZ / this.cellSize); row <= lastRow; row++) {
        visit((column + 5000) * 10000 + row + 5000)
      }
    }
  }
}
