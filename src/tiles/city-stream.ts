import { Group } from 'three'
import { TILES_PER_SIDE, tileIndex, tileOrigin } from '../../city-format/area.ts'
import type { WallCollisions } from '../buildings/wall-collisions.ts'
import type { Horizon } from '../ground/horizon.ts'
import type { Terrain } from '../ground/terrain.ts'
import type { ParkedCars } from '../parking/parked-cars.ts'
import type { StreetFurniture } from '../streets/street-furniture.ts'
import { TileLoader } from './tile-loader.ts'
import type { TileParts } from './tile-message.ts'
import { type TileMaterials, TileView } from './tile-view.ts'

interface StreamSettings {
  /** Tiles to each side of the player. */
  reach: number
  surfacePixels: number
  workers: number
  detailDistance: number
}

const RETRY_DELAY = 3000

/** Keeps the city loaded around the player and forgets what is left behind. */
export class CityStream extends Group {
  private readonly views = new Map<string, TileView>()
  private readonly requested = new Set<string>()
  private readonly arrived: TileParts[] = []
  private readonly loader: TileLoader
  private center = { column: Number.NaN, row: Number.NaN }
  private readonly terrain: Terrain
  private readonly walls: WallCollisions
  private readonly horizon: Horizon
  private readonly parkedCars: ParkedCars
  private readonly furniture: StreetFurniture
  private readonly materials: TileMaterials
  private readonly settings: StreamSettings

  constructor(
    terrain: Terrain,
    walls: WallCollisions,
    horizon: Horizon,
    parkedCars: ParkedCars,
    furniture: StreetFurniture,
    materials: TileMaterials,
    settings: StreamSettings,
  ) {
    super()
    this.terrain = terrain
    this.walls = walls
    this.horizon = horizon
    this.parkedCars = parkedCars
    this.furniture = furniture
    this.materials = materials
    this.settings = settings
    this.loader = new TileLoader(
      settings.workers,
      (parts) => this.arrived.push(parts),
      (column, row) => setTimeout(() => this.retry(column, row), RETRY_DELAY),
    )
  }

  /** From 0 to 1: how much of the surroundings is ready. */
  get progress(): number {
    return this.requested.size === 0 ? 0 : this.views.size / this.requested.size
  }

  update(x: number, z: number) {
    const column = tileIndex(x)
    const row = tileIndex(z)
    if (column !== this.center.column || row !== this.center.row) {
      this.center = { column, row }
      this.dropFarTiles()
      this.requestNearTiles()
    }
    const parts = this.arrived.shift()
    if (parts) this.show(parts)
    for (const view of this.views.values()) view.showDetailsNear(x, z, this.settings.detailDistance)
  }

  private requestNearTiles() {
    const { reach, surfacePixels } = this.settings
    const wanted: { column: number; row: number; distance: number }[] = []
    for (let column = this.center.column - reach; column <= this.center.column + reach; column++) {
      for (let row = this.center.row - reach; row <= this.center.row + reach; row++) {
        const isInCity = column >= 0 && row >= 0 && column < TILES_PER_SIDE && row < TILES_PER_SIDE
        if (!isInCity || this.requested.has(keyOf(column, row))) continue
        wanted.push({ column, row, distance: Math.hypot(column - this.center.column, row - this.center.row) })
      }
    }
    wanted.sort((a, b) => a.distance - b.distance)
    for (const { column, row } of wanted) {
      this.requested.add(keyOf(column, row))
      this.loader.request({ column, row, surfacePixels })
    }
  }

  private retry(column: number, row: number) {
    if (this.isNear(column, row)) this.loader.request({ column, row, surfacePixels: this.settings.surfacePixels })
    else this.requested.delete(keyOf(column, row))
  }

  private show(parts: TileParts) {
    const { column, row, heights, walls } = parts
    const key = keyOf(column, row)
    if (!this.isNear(column, row)) {
      this.requested.delete(key)
      parts.land.close()
      parts.surfaces.close()
      parts.signs.close()
      return
    }
    const view = new TileView(parts, this.materials)
    this.terrain.addPatch(column, row, heights)
    this.walls.add(key, walls, tileOrigin(column), tileOrigin(row))
    this.parkedCars.park(key, parts.parked, tileOrigin(column), tileOrigin(row))
    this.furniture.addTile(key, parts.furniture, tileOrigin(column), tileOrigin(row))
    this.views.set(key, view)
    this.add(view)
    this.cutHorizon()
  }

  private dropFarTiles() {
    for (const [key, view] of this.views) {
      if (this.isNear(view.column, view.row)) continue
      this.remove(view)
      view.dispose()
      this.terrain.removePatch(view.column, view.row)
      this.walls.remove(key)
      this.parkedCars.removeTile(key)
      this.furniture.removeTile(key)
      this.views.delete(key)
      this.requested.delete(key)
    }
    this.cutHorizon()
  }

  /** The hole is the largest square around the player that is completely loaded. */
  private cutHorizon() {
    const { column, row } = this.center
    const isShown = (c: number, r: number) =>
      this.views.has(keyOf(c, r)) || c < 0 || r < 0 || c >= TILES_PER_SIDE || r >= TILES_PER_SIDE
    let reach = -1
    grow: while (reach < this.settings.reach) {
      const next = reach + 1
      for (let i = -next; i <= next; i++) {
        const isRingShown =
          isShown(column + i, row - next) &&
          isShown(column + i, row + next) &&
          isShown(column - next, row + i) &&
          isShown(column + next, row + i)
        if (!isRingShown) break grow
      }
      reach = next
    }
    this.horizon.cutAway(column - reach, row - reach, column + reach, row + reach)
  }

  /** One tile of margin, so walking along an edge doesn't load and drop the same tiles. */
  private isNear(column: number, row: number): boolean {
    const distance = Math.max(Math.abs(column - this.center.column), Math.abs(row - this.center.row))
    return distance <= this.settings.reach + 1
  }
}

function keyOf(column: number, row: number): string {
  return `${column}-${row}`
}
